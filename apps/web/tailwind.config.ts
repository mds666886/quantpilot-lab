import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        terminal: "#08111c",
        panel: "rgba(14, 25, 39, 0.78)",
        line: "rgba(148, 163, 184, 0.18)",
        mint: "#35d49a",
        amber: "#f5c451",
        danger: "#fb7185"
      },
      boxShadow: {
        glow: "0 18px 80px rgba(36, 211, 163, 0.12)"
      }
    }
  },
  plugins: []
};

export default config;

