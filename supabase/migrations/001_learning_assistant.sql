-- CSE Concepts: accounts, saved progress, knowledge base and chat history.
-- Run once in the Supabase SQL editor. Running it again is safe.
create extension if not exists vector with schema extensions;
create schema if not exists private;

-- ---------- people ----------
create table if not exists public.profiles(
  id uuid primary key references auth.users(id) on delete cascade,
  name text not null default '' check (length(name)<=80),
  role text not null default 'student' check (role in ('student','admin')),
  created_at timestamptz not null default now());

create or replace function private.new_user() returns trigger language plpgsql security definer set search_path='' as $$
begin
  insert into public.profiles(id,name) values(new.id,left(coalesce(new.raw_user_meta_data->>'full_name',new.raw_user_meta_data->>'name',split_part(coalesce(new.email,''),'@',1)),80))
  on conflict (id) do nothing;
  return new;
end $$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users for each row execute function private.new_user();

create or replace function private.is_admin() returns boolean language sql stable security definer set search_path='' as
$$ select exists(select 1 from public.profiles where id=(select auth.uid()) and role='admin') $$;
grant usage on schema private to authenticated;
revoke all on function private.is_admin() from public;
grant execute on function private.is_admin() to authenticated;

-- ---------- progress, one row for each student ----------
create table if not exists public.progress(
  user_id uuid primary key references auth.users(id) on delete cascade,
  data jsonb not null default '{}' check (pg_column_size(data)<600000),
  updated_at timestamptz not null default now());

-- ---------- knowledge base, read only by the server ----------
create table if not exists public.chunks(
  id text primary key, lesson text not null, area text not null, course text not null, topic text not null,
  section text not null default '', url text not null, body text not null, hash text not null,
  embedding extensions.vector(384) not null,
  words tsvector generated always as (setweight(to_tsvector('english',topic||' '||section),'A')||setweight(to_tsvector('english',body),'B')) stored);
create index if not exists chunks_words on public.chunks using gin(words);
create index if not exists chunks_near on public.chunks using hnsw(embedding extensions.vector_ip_ops);
create index if not exists chunks_lesson on public.chunks(lesson);

create table if not exists public.videos(
  id text primary key check (id ~ '^[A-Za-z0-9_-]{11}$'), title text not null check (length(title)<=200),
  lesson text not null, created_at timestamptz not null default now());
create index if not exists videos_lesson on public.videos(lesson);

-- ---------- chats ----------
create table if not exists public.chats(
  id uuid primary key default gen_random_uuid(), user_id uuid not null references auth.users(id) on delete cascade,
  title text not null default '', created_at timestamptz not null default now(), updated_at timestamptz not null default now());
create index if not exists chats_user on public.chats(user_id,updated_at desc);
create table if not exists public.messages(
  id bigint generated always as identity primary key, chat_id uuid not null references public.chats(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade, role text not null check (role in ('user','assistant')),
  body text not null, sources jsonb not null default '[]', model text, rating smallint check (rating in (-1,1)),
  created_at timestamptz not null default now());
create index if not exists messages_chat on public.messages(chat_id,id);
create index if not exists messages_user on public.messages(user_id);

create table if not exists public.usage(
  user_id uuid not null references auth.users(id) on delete cascade, day date not null, n int not null default 0, primary key(user_id,day));

-- ---------- who may do what ----------
alter table public.profiles enable row level security;
alter table public.progress enable row level security;
alter table public.chunks enable row level security;
alter table public.videos enable row level security;
alter table public.chats enable row level security;
alter table public.messages enable row level security;
alter table public.usage enable row level security;
revoke all on public.profiles,public.progress,public.chunks,public.videos,public.chats,public.messages,public.usage from anon,authenticated;
grant select on public.profiles,public.progress,public.chats,public.messages,public.usage to authenticated;
grant update(name) on public.profiles to authenticated;            -- nobody can change their own role
grant insert(user_id,data,updated_at),update(user_id,data,updated_at) on public.progress to authenticated;
grant delete on public.chats to authenticated;
grant update(rating) on public.messages to authenticated;
grant select on public.videos to anon,authenticated;
grant insert,update,delete on public.videos to authenticated;
grant all on public.profiles,public.progress,public.chunks,public.videos,public.chats,public.messages,public.usage to service_role;

do $$ declare p record; begin
  for p in select policyname,tablename from pg_policies where schemaname='public' and tablename in('profiles','progress','videos','chats','messages','usage') loop
    execute format('drop policy %I on public.%I',p.policyname,p.tablename);
  end loop; end $$;
create policy "own profile" on public.profiles for select to authenticated using (id=(select auth.uid()));
create policy "own name" on public.profiles for update to authenticated using (id=(select auth.uid())) with check (id=(select auth.uid()));
create policy "read own progress" on public.progress for select to authenticated using (user_id=(select auth.uid()));
create policy "start own progress" on public.progress for insert to authenticated with check (user_id=(select auth.uid()));
create policy "save own progress" on public.progress for update to authenticated using (user_id=(select auth.uid())) with check (user_id=(select auth.uid()));
create policy "read videos" on public.videos for select to anon,authenticated using (true);
create policy "admin adds videos" on public.videos for insert to authenticated with check ((select private.is_admin()));
create policy "admin edits videos" on public.videos for update to authenticated using ((select private.is_admin())) with check ((select private.is_admin()));
create policy "admin removes videos" on public.videos for delete to authenticated using ((select private.is_admin()));
create policy "own chats" on public.chats for select to authenticated using (user_id=(select auth.uid()));
create policy "delete own chats" on public.chats for delete to authenticated using (user_id=(select auth.uid()));
create policy "own messages" on public.messages for select to authenticated using (user_id=(select auth.uid()));
create policy "rate own answers" on public.messages for update to authenticated using (user_id=(select auth.uid()) and role='assistant') with check (user_id=(select auth.uid()) and role='assistant');
create policy "own usage" on public.usage for select to authenticated using (user_id=(select auth.uid()));

-- ---------- functions that only the server calls ----------
-- One question is counted here. False when the student or the whole site has used up today's questions.
create or replace function public.take_question(p_user uuid,p_user_limit int,p_site_limit int) returns text language plpgsql security definer set search_path='' as $$
declare d date:=(now() at time zone 'Asia/Kolkata')::date; c int; s int;
begin
  perform pg_advisory_xact_lock(7301);
  select coalesce(sum(n),0) into s from public.usage where day=d;
  if s>=p_site_limit then return 'site'; end if;
  insert into public.usage as u(user_id,day,n) values(p_user,d,1) on conflict(user_id,day) do update set n=u.n+1 where u.n<p_user_limit returning n into c;
  if c is null then return 'user'; end if;
  return (p_user_limit-c)::text;
end $$;
create or replace function public.give_back(p_user uuid) returns void language sql security definer set search_path='' as
$$ update public.usage set n=greatest(0,n-1) where user_id=p_user and day=(now() at time zone 'Asia/Kolkata')::date $$;

-- Meaning and exact words together: reciprocal rank fusion of vector and full text search.
create or replace function public.find_chunks(p_vec extensions.vector(384),p_text text,p_lesson text default '',p_n int default 8)
returns table(id text,lesson text,area text,course text,topic text,section text,url text,body text,near real,score real)
language sql stable security definer set search_path='public','extensions' as $$
  with q as (select nullif(array_to_string(array(select quote_literal(lexeme)||':*' from unnest(to_tsvector('english',p_text)) limit 12),' | '),'')::tsquery t),
  v as (select c.id,row_number() over(order by c.embedding <#> p_vec) r from chunks c where p_vec is not null order by c.embedding <#> p_vec limit 30),
  w as (select c.id,row_number() over(order by ts_rank_cd(c.words,q.t,1) desc) r from chunks c,q where c.words @@ q.t order by ts_rank_cd(c.words,q.t,1) desc limit 30),
  f as (select coalesce(v.id,w.id) id,coalesce(1.0/(50+v.r),0)+coalesce(0.8/(50+w.r),0) s from v full join w using(id))
  select c.id,c.lesson,c.area,c.course,c.topic,c.section,c.url,c.body,(-(c.embedding <#> p_vec))::real,(f.s+case when p_lesson<>'' and c.lesson=p_lesson then 0.006 else 0 end)::real
  from f join chunks c using(id) order by 10 desc limit least(p_n,20) $$;

revoke all on function public.take_question(uuid,int,int),public.give_back(uuid),public.find_chunks(extensions.vector,text,text,int) from public,anon,authenticated;
grant execute on function public.take_question(uuid,int,int),public.give_back(uuid),public.find_chunks(extensions.vector,text,text,int) to service_role;

-- Numbers for the admin page.
create or replace function public.admin_stats() returns jsonb language plpgsql stable security definer set search_path='' as $$
begin
  if not private.is_admin() then raise exception 'not allowed' using errcode='42501'; end if;
  return jsonb_build_object('students',(select count(*) from public.profiles),'chunks',(select count(*) from public.chunks),
   'today',(select coalesce(sum(n),0) from public.usage where day=(now() at time zone 'Asia/Kolkata')::date),
   'week',(select coalesce(sum(n),0) from public.usage where day>(now() at time zone 'Asia/Kolkata')::date-7),
   'good',(select count(*) from public.messages where rating=1),'bad',(select count(*) from public.messages where rating=-1),
   'models',(select coalesce(jsonb_object_agg(model,n),'{}') from (select model,count(*) n from public.messages where role='assistant' and created_at>now()-interval '7 days' group by model) x),
   'missed',(select coalesce(jsonb_agg(q),'[]') from (select m.body q from public.messages a join lateral (select body from public.messages b where b.chat_id=a.chat_id and b.id<a.id and b.role='user' order by b.id desc limit 1) m on true
      where a.role='assistant' and (a.rating=-1 or a.sources='[]'::jsonb) order by a.id desc limit 25) y));
end $$;
revoke all on function public.admin_stats() from public,anon;
grant execute on function public.admin_stats() to authenticated;
