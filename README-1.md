# Mesa

A lightweight, mobile-first restaurant management app built as a single React component. Mesa helps small restaurant owners track sales, expenses, inventory, staff, and suppliers — with an AI-style assistant that surfaces recommendations from their own numbers.

## Features

- **Dashboard** — today's profit, monthly revenue, business health score, low-stock alerts, quick actions
- **Inventory** — track stock items, purchase/selling price, minimum stock levels, waste
- **Expenses & Sales** — log daily expenses by category, record sales, view breakdowns
- **Team** — manage staff, shifts, salaries, advances, and payment history
- **Reports** — profit & loss, business assistant with data-driven recommendations, Excel import/export
- **Suppliers** — track suppliers, contacts, outstanding payments, ratings
- **Cost Calculator** — price a dish correctly based on ingredient, packaging, labour, and overhead costs
- **Settings** — business info, dark/light mode, install-as-app (PWA-style), language toggle

## Language support

Mesa supports **English** and **Hinglish** (Hindi in Roman script), toggled from Settings → Appearance. English is the default. Translations are handled via a lightweight `LangContext` + `TR` dictionary — UI primitives (`Panel`, `StatCard`, `EmptyState`, `Field`, `FormDrawer`, `Btn`) auto-translate their text, so most new UI added to those components gets Hinglish support for free.

## Tech stack

- React (functional components, hooks, Context API)
- Tailwind CSS utility classes
- [Recharts](https://recharts.org/) for charts
- [SheetJS (xlsx)](https://sheetjs.com/) for Excel import/export
- [lucide-react](https://lucide.dev/) for icons

## Getting started

This file is currently a single component (`mesa-app.jsx`) intended to be dropped into a React project (e.g. Vite or Create React App) that already has Tailwind, Recharts, xlsx, and lucide-react configured.

```bash
npm install react react-dom recharts xlsx lucide-react
```

Then import and render the default-exported component in your app entry point.

## Data storage

All data (products, expenses, sales, employees, suppliers) currently lives in in-memory React state passed down via props — no backend is wired up yet. Excel import/export (Reports tab) can be used as a manual save/restore mechanism in the meantime.

## Notes / known limitations

- A handful of dynamic report insights (sentences with embedded numbers, e.g. "X is eating Y% of spending") only partially translate to Hinglish — the surrounding sentence stays in English.
- Category fields (e.g. expense category) use a combo input — pick from suggestions or type your own.

## License

Add a license of your choice (MIT is a common default for small projects like this).
