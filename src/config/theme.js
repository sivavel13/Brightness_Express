// THE ONE PLACE to change the look of the site.
export const theme = {
  colors: {
    primary: '#16845B',
    secondary: '#A3D9A5',
    accent: '#FFB84D',
    background: '#FFFDF5',
    text: '#26332C',
    surface: '#FFFFFF',
    onPrimary: '#FFFFFF',
    onAccent: '#26332C',
    danger: '#B42318',
  },
  fonts: {
    heading: 'Poppins',
    body: 'Inter',
    weights: { medium: 500, semibold: 600, bold: 700 },
  },
  text: { xs: '0.75rem', sm: '0.875rem', md: '1rem', lg: '1.25rem', xl: 'clamp(1.35rem, 3vw, 1.9rem)', xxl: 'clamp(1.9rem, 5vw, 3.25rem)', leading: '1.55' },
  space: { 1: '0.25rem', 2: '0.5rem', 3: '0.75rem', 4: '1rem', 5: '1.5rem', 6: '2rem', 7: '3rem', 8: '4rem' },
  radius: { sm: '8px', md: '14px', lg: '22px', pill: '999px' },
  shadows: { soft: '0 2px 10px rgb(38 51 44 / 0.07)', lifted: '0 10px 28px rgb(38 51 44 / 0.14)' },
  button: { radius: '999px', height: '44px', paddingX: '1.25rem', weight: 600, transform: 'none' },
  card: { radius: '18px', padding: '0.75rem', border: '1px solid rgb(38 51 44 / 0.08)', shadow: '0 2px 10px rgb(38 51 44 / 0.07)', hoverLift: '-4px' },
  layout: { maxWidth: '1200px' },
  motion: { speed: '200ms' },
  // Restart the dev server after changing breakpoints (they are compiled into the CSS).
  breakpoints: { tablet: 768, desktop: 1024 },
}
