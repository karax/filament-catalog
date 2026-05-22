<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue";
import { useRouter } from "vue-router";

import { api, type Filament, type FilamentInput, type UsageLog } from "@/api";
import FilamentDialog from "@/components/FilamentDialog.vue";
import UsageDialog from "@/components/UsageDialog.vue";

const props = defineProps<{ id: number }>();
const router = useRouter();

const filament = ref<Filament | null>(null);
const usage = ref<UsageLog[]>([]);
const loading = ref(false);
const notFound = ref(false);

const editOpen = ref(false);
const usageOpen = ref(false);
const confirmDelete = ref(false);

const snackbar = ref({ show: false, text: "", color: "primary" });

const remainingPct = computed(() => {
  if (!filament.value || filament.value.remaining_g === null) return 0;
  return Math.max(
    0,
    Math.min(100, (filament.value.remaining_g / filament.value.weight_g) * 100),
  );
});

const remainingColor = computed(() => {
  if (remainingPct.value < 15) return "error";
  if (remainingPct.value < 40) return "warning";
  return "success";
});

const usageHeaders = [
  { title: "Quando", key: "timestamp" },
  { title: "Quantidade", key: "amount_g", align: "end" as const },
  { title: "Notas", key: "notes" },
];

async function load() {
  loading.value = true;
  notFound.value = false;
  try {
    filament.value = await api.getFilament(props.id);
    usage.value = await api.listUsage(props.id);
  } catch (e) {
    const status = (e as { response?: { status?: number } }).response?.status;
    if (status === 404) {
      notFound.value = true;
    } else {
      notify(`Erro: ${(e as Error).message}`, "error");
    }
  } finally {
    loading.value = false;
  }
}

onMounted(load);
watch(() => props.id, load);

function notify(text: string, color = "primary") {
  snackbar.value = { show: true, text, color };
}

async function onSave(input: FilamentInput) {
  if (!filament.value) return;
  try {
    await api.updateFilament(filament.value.id, input);
    notify("Filamento atualizado");
    editOpen.value = false;
    await load();
  } catch (e) {
    notify(`Erro: ${(e as Error).message}`, "error");
  }
}

async function onUsage(amount_g: number, notes: string | null) {
  if (!filament.value) return;
  try {
    await api.logUsage(filament.value.id, amount_g, notes);
    notify("Uso registado");
    usageOpen.value = false;
    await load();
  } catch (e) {
    const msg = (e as { response?: { data?: { error?: string } } }).response?.data
      ?.error;
    notify(`Erro: ${msg ?? (e as Error).message}`, "error");
  }
}

async function doDelete() {
  if (!filament.value) return;
  try {
    await api.deleteFilament(filament.value.id);
    confirmDelete.value = false;
    router.push({ name: "list" });
  } catch (e) {
    notify(`Erro: ${(e as Error).message}`, "error");
  }
}

function formatTs(ts: string | null): string {
  if (!ts) return "—";
  return new Date(ts).toLocaleString();
}
</script>

<template>
  <div class="d-flex align-center mb-4 ga-2">
    <v-btn icon="mdi-arrow-left" variant="text" @click="router.push({ name: 'list' })" />
    <h2 v-if="filament" class="text-h5">{{ filament.name }}</h2>
    <h2 v-else-if="loading" class="text-h5 text-disabled">A carregar…</h2>
    <h2 v-else-if="notFound" class="text-h5 text-error">Filamento não encontrado</h2>
  </div>

  <template v-if="filament">
    <v-row>
      <v-col cols="12" md="5">
        <v-card>
          <v-card-text>
            <div class="text-overline mb-2">Restante</div>
            <div class="d-flex align-center ga-3 mb-4">
              <div class="text-h4">
                {{ filament.remaining_g?.toFixed(0) ?? "?" }} g
              </div>
              <div class="text-caption text-disabled">
                / {{ filament.weight_g.toFixed(0) }} g
              </div>
            </div>
            <v-progress-linear
              :model-value="remainingPct"
              :color="remainingColor"
              height="10"
              rounded
            />

            <v-divider class="my-4" />

            <v-list density="compact" lines="two">
              <v-list-item v-if="filament.brand" title="Marca" :subtitle="filament.brand" />
              <v-list-item v-if="filament.material_type" title="Tipo" :subtitle="filament.material_type" />
              <v-list-item v-if="filament.color" title="Cor" :subtitle="filament.color" />
              <v-list-item
                v-if="filament.nozzle_temp"
                title="Temperatura do bico"
                :subtitle="`${filament.nozzle_temp} °C`"
              />
              <v-list-item
                v-if="filament.bed_temp"
                title="Temperatura da mesa"
                :subtitle="`${filament.bed_temp} °C`"
              />
              <v-list-item v-if="filament.notes" title="Notas" :subtitle="filament.notes" />
            </v-list>
          </v-card-text>
          <v-card-actions>
            <v-btn prepend-icon="mdi-pencil" @click="editOpen = true">Editar</v-btn>
            <v-btn
              color="primary"
              variant="flat"
              prepend-icon="mdi-printer-3d"
              @click="usageOpen = true"
            >
              Registar uso
            </v-btn>
            <v-spacer />
            <v-btn
              icon="mdi-delete"
              variant="text"
              color="error"
              @click="confirmDelete = true"
            />
          </v-card-actions>
        </v-card>
      </v-col>

      <v-col cols="12" md="7">
        <v-card>
          <v-card-title>Histórico de utilização</v-card-title>
          <v-data-table
            :headers="usageHeaders"
            :items="usage"
            no-data-text="Sem registos ainda."
            items-per-page="25"
          >
            <template #[`item.timestamp`]="{ item }">
              {{ formatTs(item.timestamp) }}
            </template>
            <template #[`item.amount_g`]="{ item }">
              {{ item.amount_g.toFixed(1) }} g
            </template>
            <template #[`item.notes`]="{ item }">
              <span v-if="item.notes">{{ item.notes }}</span>
              <span v-else class="text-disabled">—</span>
            </template>
          </v-data-table>
        </v-card>
      </v-col>
    </v-row>

    <FilamentDialog v-model="editOpen" :filament="filament" @save="onSave" />
    <UsageDialog
      v-model="usageOpen"
      :filament-name="filament.name"
      :remaining-g="filament.remaining_g"
      @save="onUsage"
    />

    <v-dialog v-model="confirmDelete" max-width="420">
      <v-card>
        <v-card-title>Remover filamento?</v-card-title>
        <v-card-text>
          Tens a certeza que queres remover
          <strong>{{ filament.name }}</strong>? O histórico de uso também será removido.
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="confirmDelete = false">Cancelar</v-btn>
          <v-btn color="error" variant="flat" @click="doDelete">Remover</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </template>

  <v-snackbar v-model="snackbar.show" :color="snackbar.color" timeout="3000">
    {{ snackbar.text }}
  </v-snackbar>
</template>
