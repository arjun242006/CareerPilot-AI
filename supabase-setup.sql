-- Supabase PostgreSQL Migration for CareerPilot AI
-- Run this in the Supabase SQL Editor after connecting your Supabase project

-- Create the users table with full_name and email
create table if not exists public.users (
  id uuid default gen_random_uuid() primary key,
  full_name text,
  email text unique not null,
  hashed_password text not null,
  created_at timestamp with time zone default timezone('utc'::text, now()) not null,
  updated_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Enable RLS
alter table public.users enable row level security;

-- Create policies for authenticated users
create policy "Users can view their own profile" on public.users
  for select using (auth.uid() = id);

create policy "Users can update their own profile" on public.users
  for update using (auth.uid() = id);

-- Create resumes table (one-to-one with users via user_id)
create table if not exists public.resumes (
  id uuid default gen_random_uuid() primary key,
  user_id uuid unique references public.users(id) on delete cascade,
  filename text,
  original_name text,
  file_path text,
  parsed_data jsonb,
  created_at timestamp with time zone default timezone('utc'::text, now()) not null,
  updated_at timestamp with time zone default timezone('utc'::text, now()) not null
);

alter table public.resumes enable row level security;

create policy "Users can view their own resumes" on public.resumes
  for select using (auth.uid() = user_id);

create policy "Users can insert their own resumes" on public.resumes
  for insert with check (auth.uid() = user_id);

create policy "Users can update their own resumes" on public.resumes
  for update using (auth.uid() = user_id);

-- Create sessions table for JWT auth
create table if not exists public.sessions (
  id uuid default gen_random_uuid() primary key,
  user_id uuid references public.users(id) on delete cascade,
  token text not null,
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

alter table public.sessions enable row level security;

create policy "Users can view their own sessions" on public.sessions
  for select using (auth.uid() = user_id);

-- Create index for faster auth lookups
create index idx_users_email on public.users(email);
create index idx_resumes_user_id on public.resumes(user_id);

grant all on public.users, public.resumes, public.sessions to authenticated;
grant usage on schema public to public;

comment on table public.users is 'User accounts with full_name, email, and hashed_password';
comment on table public.resumes is 'Resume uploads linked to users (one per user)';
comment on table public.sessions is 'JWT sessions for auth';