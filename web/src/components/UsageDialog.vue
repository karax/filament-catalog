<script setup lang="ts">
import { ref, watch } from "vue";

const props = defineProps<{
  modelValue: boolean;
  filamentName?: string;
  remainingG?: number | null;
}>();

const emit = defineEmits<{
  "update:modelValue": [value: boolean];
  save: [amount_g: number, notes: string | null];
}>();

const amount = ref<number | null>(null);
const notes = ref<string>("");

watch(
  () => props.modelValue,
  (open) => {
    if (open) {
      amount.value = null;
      notes.value = "";
    }
  },
);

function close() {
  emit("update:modelValue", false);
}

function save() {
  if (!amount.value || amount.value <= 0) return;
  emit("save", amount.value, notes.value || null);
}
</script>

<template>
  <v-dialog
    :model-value="modelValue"
    @update:model-value="emit('update:modelValue', $event)"
    max-width="480"
    persistent
  >
    <v-card>
      <v-card-title>Registar uso</v-card-title>
      <v-card-subtitle v-if="filamentName">
        {{ filamentName }}
        <span v-if="remainingG !== null && remainingG !== undefined">
          — restante {{ remainingG.toFixed(1) }} g
        </span>
      </v-card-subtitle>
      <v-card-text>
        <v-form @submit.prevent="save">
          <v-text-field
            v-model.number="amount"
            label="Quantidade gasta (g) *"
            type="number"
            min="0"
            autofocus
          />
          <v-textarea v-model="notes" label="Notas (opcional)" rows="2" auto-grow />
        </v-form>
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn variant="text" @click="close">Cancelar</v-btn>
        <v-btn
          color="primary"
          variant="flat"
          :disabled="!amount || amount <= 0"
          @click="save"
        >
          Registar
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>
