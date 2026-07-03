import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        display: ["Space Grotesk", "sans-serif"],
        body: ["Manrope", "sans-serif"],
      },
      colors: {
        base: "#F2F5F7",
        surface: "#FFFFFF",
        ink: "#0A1A2F",
        ocean: "#0D9488",
        amber: "#D97706",
        cherry: "#BE123C",
        slate: "#4B5563",
      },
      boxShadow: {
        soft: "0 20px 50px -30px rgba(10, 26, 47, 0.35)",
      },
      keyframes: {
        floatIn: {
          "0%": { opacity: "0", transform: "translateY(10px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        floatIn: "floatIn 0.45s ease-out forwards",
      },
    },
  },
  plugins: [],
};

export default config;
