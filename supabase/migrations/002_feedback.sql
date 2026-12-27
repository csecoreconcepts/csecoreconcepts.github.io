-- Messages from visitors. Anyone may send one, only an admin may read them.
create table if not exists private.keys(name text primary key, value text not null);
insert into private.keys values('salt',gen_random_uuid()::text||gen_random_uuid()::text) on conflict do nothing;
create table if not exists public.feedback(
  id bigint generated always as identity primary key, kind text not null check (kind in ('mistake','idea','other')),
  page text not null default '' check (length(page)<=200), body text not null check (length(body) between 5 and 2000),
  sender text not null, created_at timestamptz not null default now());
create index if not exists feedback_day on public.feedback(created_at);
alter table public.feedback enable row level security;
revoke all on public.feedback from anon,authenticated;
grant select(id,kind,page,body,created_at),delete on public.feedback to authenticated;
grant all on public.feedback to service_role;
drop policy if exists "admin reads feedback" on public.feedback; drop policy if exists "admin removes feedback" on public.feedback;
create policy "admin reads feedback" on public.feedback for select to authenticated using ((select private.is_admin()));
create policy "admin removes feedback" on public.feedback for delete to authenticated using ((select private.is_admin()));
-- The only way in. 5 messages a day from one connection, 200 a day in all. The address itself is never stored:
-- "sender" is a one-way code that changes every day.
create or replace function public.send_feedback(p_kind text,p_page text,p_body text) returns text language plpgsql security definer set search_path='' as $$
declare h json:=coalesce(nullif(current_setting('request.headers',true),''),'{}')::json; ip text; s text; b text:=btrim(coalesce(p_body,''));
begin
  if length(b)<5 or length(b)>2000 or p_kind not in ('mistake','idea','other') then return 'invalid'; end if;
  ip:=coalesce(h->>'cf-connecting-ip',split_part(coalesce(h->>'x-forwarded-for',''),',',1));
  s:=encode(sha256(convert_to(ip||current_date::text||(select value from private.keys where name='salt'),'UTF8')),'hex');
  perform pg_advisory_xact_lock(7302);
  if (select count(*) from public.feedback where created_at>now()-interval '1 day')>=200 then return 'full'; end if;
  if (select count(*) from public.feedback where sender=s and created_at>now()-interval '1 day')>=5 then return 'limit'; end if;
  insert into public.feedback(kind,page,body,sender) values(p_kind,left(coalesce(p_page,''),200),b,s);
  return 'ok';
end $$;
revoke all on function public.send_feedback(text,text,text) from public;
grant execute on function public.send_feedback(text,text,text) to anon,authenticated;
