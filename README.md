# Weekend Deal Bot 🛫

Telegram Bot für günstige Wochenend-Flüge ab Bukarest (OTP).

## Commands

- `/pull` - Top 10 billigste Flüge (alle Ziele, nächste 8 Wochen)
- `/pull december` - Nur Dezember
- `/pull germany` - Nur Deutschland  
- `/pull december germany` - Kombiniert
- `/help` - Alle Optionen anzeigen

## Verfügbare Filter

**Länder:** germany, italy, spain, greece, uk, france, balkans, portugal, netherlands, austria, switzerland, poland, turkey, croatia, hungary, czech

**Monate:** january - december (auch deutsch: januar, dezember, etc.)

## Deployment auf Railway.app

1. Geh zu [railway.app](https://railway.app)
2. "New Project" → "Deploy from GitHub repo"
3. Repo auswählen
4. Fertig! Bot startet automatisch.

**Kosten:** $0 (Free Tier: 500 Stunden/Monat = reicht locker)

## Automatischer Scan

Jeden Tag um 22:00 Uhr sendet der Bot automatisch die Top 10 Deals.
