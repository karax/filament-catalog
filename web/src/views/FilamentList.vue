<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";

import { api, type Filament, type FilamentInput } from "@/api";
import FilamentDialog from "@/components/FilamentDialog.vue";
import UsageDialog from "@/components/UsageDialog.vue";

const router = useRouter();

const filaments = ref<Filament[]>([]);
const loading = ref(false);
const search = ref("");

const dialogOpen = ref(false);
const editing = ref<Filament | null>(null);

const usageOpen = ref(false);
const usageTarget = ref<Filament | null>(null);

const confirmDelete = ref<Filament | null>(null);

const snackbar = ref({ show: false, text: "", color: "primary" });

const headers = [
  { title: "Nome", key: "name" },
  { title: "Marca", key: "brand" },
  { title: "Tipo", key: "material_type" },
  { title: "Cor", key: "color" },
  { title: "Restante", key: "remaining_g", align: "end" as const, width: 220 },
  { title: "", key: "actions", sortable: false, align: "end" as const, width: 220 },
];

const filtered = computed(() => {
  const q = search.value.trim().toLowerCase();
  if (!q) return filaments.value;
  return filaments.value.filter((f) =>
    [f.name, f.brand, f.material_type, f.color]
      .filter(Boolean)
      .some((v) => v!.toLowerCase().includes(q)),
  );
});

async function refresh() {
  loading.value = true;
  try {
    filaments.value = await api.listFilaments();
  } finally {
    loading.value = false;
  }
}

onMounted(refresh);

function openCreate() {
  editing.value = null;
  dialogOpen.value = true;
}

function openEdit(f: Filament) {
  editing.value = f;
  dialogOpen.value = true;
}

function openUsage(f: Filament) {
  usageTarget.value = f;
  usageOpen.value = true;
}

function notify(text: string, color = "primary") {
  snackbar.value = { show: true, text, color };
}

async function onSave(input: FilamentInput) {
  try {
    if (editing.value) {
      await api.updateFilament(editing.value.id, input);
      notify("Filamento atualizado");
    } else {
      await api.createFilament(input);
      notify("Filamento criado");
    }
    dialogOpen.value = false;
    await refresh();
  } catch (e) {
    notify(`Erro: ${(e as Error).message}`, "error");
  }
}

async function onUsage(amount_g: number, notes: string | null) {
  if (!usageTarget.value) return;
  try {
    await api.logUsage(usageTarget.value.id, amount_g, notes);
    notify("Uso registado");
    usageOpen.value = false;
    await refresh();
  } catch (e) {
    const msg = (e as { response?: { data?: { error?: string } } }).response?.data
      ?.error;
    notify(`Erro: ${msg ?? (e as Error).message}`, "error");
  }
}

async function doDelete() {
  if (!confirmDelete.value) return;
  try {
    await api.deleteFilament(confirmDelete.value.id);
    notify("Filamento removido");
    confirmDelete.value = null;
    await refresh();
  } catch (e) {
    notify(`Erro: ${(e as Error).message}`, "error");
  }
}

function goToDetail(_: unknown, { item }: { item: Filament }) {
  router.push({ name: "detail", params: { id: item.id } });
}

function remainingPct(f: Filament): number {
  if (!f.weight_g || f.remaining_g === null) return 0;
  return Math.max(0, Math.min(100, (f.remaining_g / f.weight_g) * 100));
}

function remainingColor(pct: number): string {
  if (pct < 15) return "error";
  if (pct < 40) return "warning";
  return "success";
}
</script>

<template>
  <v-card>
    <v-card-text class="d-flex align-center ga-3 flex-wrap">
      <v-text-field
        v-model="search"
        prepend-inner-icon="mdi-magnify"
        label="Procurar"
        density="comfortable"
        hide-details
        clearable
        style="max-width: 320px"
      />
      <v-spacer />
      <v-btn color="primary" variant="flat" prepend-icon="mdi-plus" @click="openCreate">
        Novo filamento
      </v-btn>
    </v-card-text>

    <v-data-table
      :headers="headers"
      :items="filtered"
      :loading="loading"
      items-per-page="25"
      no-data-text="Sem filamentos. Adiciona o primeiro."
      @click:row="goToDetail"
    >
      <template #[`item.material_type`]="{ item }">
        <v-chip v-if="item.material_type" size="small" variant="tonal">
          {{ item.material_type }}
        </v-chip>
      </template>
      <template #[`item.color`]="{ item }">
        <span v-if="item.color">{{ item.color }}</span>
      </template>
      <template #[`item.remaining_g`]="{ item }">
        <div class="d-flex align-center ga-2 justify-end">
          <span class="text-caption text-no-wrap">
            {{ item.remaining_g?.toFixed(0) ?? "?" }} / {{ item.weight_g.toFixed(0) }} g
          </span>
          <v-progress-linear
            :model-value="remainingPct(item)"
            :color="remainingColor(remainingPct(item))"
            height="8"
            rounded
            style="max-width: 100px"
          />
        </div>
      </template>
      <template #[`item.actions`]="{ item }">
        <div @click.stop>
          <v-btn
            icon="mdi-pencil"
            variant="text"
            size="small"
            @click="openEdit(item)"
          />
          <v-btn
            icon="mdi-printer-3d"
            variant="text"
            size="small"
            @click="openUsage(item)"
          />
          <v-btn
            icon="mdi-delete"
            variant="text"
            size="small"
            color="error"
            @click="confirmDelete = item"
          />
        </div>
      </template>
    </v-data-table>
  </v-card>

  <FilamentDialog
    v-model="dialogOpen"
    :filament="editing"
    @save="onSave"
  />

  <UsageDialog
    v-model="usageOpen"
    :filament-name="usageTarget?.name"
    :remaining-g="usageTarget?.remaining_g"
    @save="onUsage"
  />

  <v-dialog :model-value="!!confirmDelete" max-width="420" @update:model-value="confirmDelete = null">
    <v-card>
      <v-card-title>Remover filamento?</v-card-title>
      <v-card-text>
        Tens a certeza que queres remover
        <strong>{{ confirmDelete?.name }}</strong>?
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn variant="text" @click="confirmDelete = null">Cancelar</v-btn>
        <v-btn color="error" variant="flat" @click="doDelete">Remover</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>

  <v-snackbar v-model="snackbar.show" :color="snackbar.color" timeout="3000">
    {{ snackbar.text }}
  </v-snackbar>
</template>
