import { createVuetify } from "vuetify";

export default createVuetify({
  theme: {
    defaultTheme: "filamentLight",
    themes: {
      filamentLight: {
        dark: false,
        colors: {
          primary: "#6750A4",
          secondary: "#625B71",
          tertiary: "#7D5260",
          surface: "#FFFBFE",
          background: "#FFFBFE",
          error: "#B3261E",
        },
      },
      filamentDark: {
        dark: true,
        colors: {
          primary: "#D0BCFF",
          secondary: "#CCC2DC",
          tertiary: "#EFB8C8",
          surface: "#1C1B1F",
          background: "#1C1B1F",
          error: "#F2B8B5",
        },
      },
    },
  },
  defaults: {
    VBtn: { variant: "tonal", rounded: "lg" },
    VCard: { rounded: "lg" },
    VTextField: { variant: "outlined", density: "comfortable" },
    VSelect: { variant: "outlined", density: "comfortable" },
    VTextarea: { variant: "outlined", density: "comfortable" },
  },
});
