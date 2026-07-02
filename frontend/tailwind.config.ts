import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        thrift: {
          cream: "#FAF9F6",
          "cream-dark": "#F0EDE6",
          brown: "#2C1810",
          "brown-mid": "#5C3D2E",
          green: "#3D7A5A",
          "green-dark": "#2D5E44",
          "green-light": "#C8E6D4",
        },
      },
    },
  },
  plugins: [],
};

export default config;
