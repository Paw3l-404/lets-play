# Let's Play — product brief

## One-liner
Web app with a Poland map full of activity pins. Find people to play/train with, chat with organizers, rate them, and filter by sport, level, and price. Listings are checked by AI for scam/spam.

## Main UX
- Home = interactive map of Poland
- Pins for activities (team sports, cycling, running, etc.)
- Filters + saved user preferences
- Listing detail + 1:1 chat with organizer
- Organizer ratings
- AI moderation on create/update

## MVP
1. Auth + profile + filter settings
2. Activity CRUD with lat/lng
3. Map + clustering + filters
4. Chat 1:1
5. AI listing moderation
6. Organizer ratings
7. Public deploy

## Stack
FastAPI + PostgreSQL + Leaflet/OSM + HTMX/Tailwind + AI API

## Cold start note
Product is nationwide on the map from day one, but user acquisition should still go city by city so pins appear where people actually look.
