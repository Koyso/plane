-- Spusti tento skript v Supabase → SQL Editor → New query → Run

create table routes (
  id bigint generated always as identity primary key,
  origin text not null,
  destination text not null,
  date_from date not null,
  date_to date not null,
  target_price numeric not null,
  created_at timestamptz default now()
);

create table price_history (
  id bigint generated always as identity primary key,
  route_id bigint references routes(id) on delete cascade,
  price numeric not null,
  currency text default 'EUR',
  flight_date date,
  checked_at timestamptz default now()
);

-- Zapneme Row Level Security (Supabase to vyžaduje)
alter table routes enable row level security;
alter table price_history enable row level security;

-- Verejný prístup pre webové rozhranie aj pre skript, ktorý kontroluje ceny.
-- POZNÁMKA: keďže je to osobný projekt bez prihlasovania, ktokoľvek so
-- SUPABASE_URL a anon kľúčom (oba sú verejné v index.html) by teoreticky
-- mohol do tabuliek zapisovať. Pre osobné sledovanie cien je to v poriadku,
-- len nezdieľaj odkaz na svoju stránku verejne / v repozitári nedávaj nič iné.
create policy "verejne citanie trás" on routes for select using (true);
create policy "verejne pridavanie trás" on routes for insert with check (true);
create policy "verejne mazanie trás" on routes for delete using (true);

create policy "verejne citanie historie" on price_history for select using (true);
create policy "verejne pridavanie historie" on price_history for insert with check (true);
