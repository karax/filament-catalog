<script setup lang="ts">
import { ref } from "vue";
import { useTheme } from "vuetify";

const theme = useTheme();
const dark = ref(false);

function toggleTheme() {
  dark.value = !dark.value;
  theme.global.name.value = dark.value ? "filamentDark" : "filamentLight";
}
</script>

<template>
  <v-app>
    <v-app-bar flat color="primary">
      <v-app-bar-title>
        <router-link to="/" class="text-white text-decoration-none">
          Catálogo de Filamentos
        </router-link>
      </v-app-bar-title>
      <v-spacer />
      <v-btn :icon="dark ? 'mdi-weather-sunny' : 'mdi-weather-night'" @click="toggleTheme" />
    </v-app-bar>
    <v-main>
      <v-container>
        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>

<style scoped>
.text-white {
  color: white;
}
</style>
