<script setup lang="ts">
import { computed, ref, watch } from "vue";

import type { Filament, FilamentInput } from "@/api";

const props = defineProps<{
  modelValue: boolean;
  filament?: Filament | null;
}>();

const emit = defineEmits<{
  "update:modelValue": [value: boolean];
  save: [input: FilamentInput];
}>();

const MATERIAL_TYPES = ["PLA", "PETG", "ABS", "ASA", "TPU", "Nylon", "PC", "PVA"];

const isEdit = computed(() => !!props.filament?.id);

const form = ref<FilamentInput>(emptyForm());
const valid = ref(false);

function emptyForm(): FilamentInput {
  return {
    name: "",
    brand: null,
    material_type: "PLA",
    color: null,
    weight_g: 1000,
    remaining_g: null,
    nozzle_temp: null,
    bed_temp: null,
    notes: null,
  };
}

watch(
  () => [props.modelValue, props.filament],
  ([open]) => {
    if (!open) return;
    form.value = props.filament
      ? { ...emptyForm(), ...props.filament }
      : emptyForm();
  },
  { immediate: true },
);

function close() {
  emit("update:modelValue", false);
}

function save() {
  if (!form.value.name) return;
  emit("save", { ...form.value });
}

const required = (v: unknown) => !!v || "Obrigatório";
</script>

<template>
  <v-dialog
    :model-value="modelValue"
    @update:model-value="emit('update:modelValue', $event)"
    max-width="640"
    persistent
  >
    <v-card>
      <v-card-title>{{ isEdit ? "Editar filamento" : "Novo filamento" }}</v-card-title>
      <v-card-text>
        <v-form v-model="valid" @submit.prevent="save">
          <v-row dense>
            <v-col cols="12" sm="8">
              <v-text-field
                v-model="form.name"
                label="Nome *"
                :rules="[required]"
                autofocus
              />
            </v-col>
            <v-col cols="12" sm="4">
              <v-text-field v-model="form.brand" label="Marca" />
            </v-col>
            <v-col cols="12" sm="6">
              <v-select
                v-model="form.material_type"
                :items="MATERIAL_TYPES"
                label="Tipo"
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field v-model="form.color" label="Cor" />
            </v-col>
            <v-col cols="6" sm="3">
              <v-text-field
                v-model.number="form.weight_g"
                label="Peso (g)"
                type="number"
              />
            </v-col>
            <v-col cols="6" sm="3">
              <v-text-field
                v-model.number="form.remaining_g"
                label="Restante (g)"
                type="number"
                hint="Vazio = igual ao peso"
                persistent-hint
              />
            </v-col>
            <v-col cols="6" sm="3">
              <v-text-field
                v-model.number="form.nozzle_temp"
                label="Bico (°C)"
                type="number"
              />
            </v-col>
            <v-col cols="6" sm="3">
              <v-text-field
                v-model.number="form.bed_temp"
                label="Mesa (°C)"
                type="number"
              />
            </v-col>
            <v-col cols="12">
              <v-textarea v-model="form.notes" label="Notas" rows="2" auto-grow />
            </v-col>
          </v-row>
        </v-form>
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn variant="text" @click="close">Cancelar</v-btn>
        <v-btn color="primary" variant="flat" :disabled="!form.name" @click="save">
          {{ isEdit ? "Guardar" : "Criar" }}
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>
