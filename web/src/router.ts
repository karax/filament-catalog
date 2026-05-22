import { createRouter, createWebHistory } from "vue-router";

import FilamentList from "@/views/FilamentList.vue";
import FilamentDetail from "@/views/FilamentDetail.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", name: "list", component: FilamentList },
    {
      path: "/filaments/:id",
      name: "detail",
      component: FilamentDetail,
      props: (route) => ({ id: Number(route.params.id) }),
    },
  ],
});

export default router;
