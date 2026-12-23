# Storefront Homepage (Brightness Express) — Frontend Requirements

> **Note:** This is a **Node.js + React + Vite** frontend project. Dependencies are managed through `package.json` and `package-lock.json` (`npm install`), not `pip`.

## Runtime Requirements
- **Node.js:** `>=20.19.0` or `>=22.12.0` (verified with `v22.14.0`)
- **npm:** `>=10.0.0` (verified with `11.1.0`)

## Production Dependencies (`package.json`)
- `lucide-react`: `^1.93.0` (installed `1.93.0`)
- `react`: `^19.3.1` (installed `19.3.1`)
- `react-dom`: `^19.3.1` (installed `19.3.1`)
- `react-router-dom`: `^7.18.8` (installed `7.18.8`)

## Development Dependencies (`package.json`)
- `@vitejs/plugin-react`: `^6.3.1` (installed `6.3.1`)
- `vite`: `^8.4.4` (installed `8.4.4`)
- `vite-plugin-singlefile`: `^2.3.4` (installed `2.3.4`)

## Setup & Build Commands
```bash
npm install
npm run dev            # Local development server
npm run build          # Production build (dist/)
npm run build:preview  # Single-file HTML preview (dist-preview/)
npm run preview        # Preview production build
```
