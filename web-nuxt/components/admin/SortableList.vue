<template>
  <div class="sl">
    <TransitionGroup name="sl-list" tag="div" class="sl-items">
      <div v-for="(item, i) in localItems" :key="itemKey(item, i)" class="sl-item" :class="{ 'sl-item-editing': editingIndex === i }">
        <div class="sl-item-head">
          <button type="button" class="sl-handle"
            :aria-label="`Mục ${i + 1}. Shift+mũi tên lên/xuống để di chuyển`"
            @keydown.up.shift.prevent="moveUp(i)" @keydown.down.shift.prevent="moveDown(i)"><IconLine name="menu" /></button>
          <div class="sl-item-content">
            <template v-if="editingIndex === i">
              <div class="sl-edit-fields">
                <slot name="edit-fields" :item="item" :index="i" :update="(field: string, val: string) => updateField(i, field, val)">
                  <div v-for="field in editableFields" :key="field" class="sl-edit-group">
                    <label class="sl-edit-label">{{ field }}</label>
                    <input :value="item[field]" :placeholder="field"
                      class="sl-edit-input"
                      @input="updateField(i, field, ($event.target as HTMLInputElement).value)" />
                  </div>
                </slot>
              </div>
            </template>
            <template v-else>
              <slot name="display" :item="item" :index="i">
                <span class="sl-item-label">{{ item[labelField] || item.label || item.title || '(không có tên)' }}</span>
                <span v-if="item.to" class="sl-item-sub">{{ item.to }}</span>
              </slot>
            </template>
          </div>
          <div class="sl-actions">
            <button type="button" class="sl-btn" :disabled="i === 0" @click="moveUp(i)" title="Lên" :aria-label="`Di chuyển mục ${i + 1} lên`"><IconLine name="chevron-up" aria-hidden="true" /></button>
            <button type="button" class="sl-btn" :disabled="i === localItems.length - 1" @click="moveDown(i)" title="Xuống" :aria-label="`Di chuyển mục ${i + 1} xuống`"><IconLine name="chevron-down" aria-hidden="true" /></button>
            <button type="button" class="sl-btn sl-btn-edit" @click="toggleEdit(i)" :title="editingIndex === i ? 'Đóng' : 'Sửa'" :aria-label="editingIndex === i ? 'Đóng chỉnh sửa' : 'Sửa mục'">
              <IconLine :name="editingIndex === i ? 'check' : 'pencil'" />
            </button>
            <button type="button" class="sl-btn sl-btn-remove" @click="removeItem(i)" title="Xóa" aria-label="Xóa mục"><IconLine name="x" /></button>
          </div>
        </div>
        <Transition name="sl-expand">
          <div v-if="item.children && editingIndex === i" class="sl-children">
            <TransitionGroup name="sl-list" tag="div" class="sl-children-list">
              <div v-for="(child, ci) in item.children" :key="`child-${ci}-${child.label}`" class="sl-child-item">
                <span class="sl-child-bullet" aria-hidden="true">›</span>
                <input :value="child.label" placeholder="Nhãn hiển thị" class="sl-edit-input sl-child-input"
                  :aria-label="`Nhãn mục con ${indexLabel(ci)}`"
                  @input="updateChild(i, indexNumber(ci), 'label', ($event.target as HTMLInputElement).value)" />
                <input :value="child.to" placeholder="/duong-dan" class="sl-edit-input sl-child-input"
                  :aria-label="`Đường dẫn mục con ${indexLabel(ci)}`"
                  @input="updateChild(i, indexNumber(ci), 'to', ($event.target as HTMLInputElement).value)" />
                <button type="button" class="sl-btn sl-btn-remove" @click="removeChild(i, indexNumber(ci))" aria-label="Xóa mục con"><IconLine name="x" /></button>
              </div>
            </TransitionGroup>
            <button type="button" class="sl-add-child" @click="addChild(i)">+ Thêm mục con</button>
          </div>
        </Transition>
      </div>
    </TransitionGroup>

    <p v-if="localItems.length === 0" class="sl-empty">Chưa có mục nào. Bấm + để thêm.</p>

    <button type="button" class="sl-add" @click="addItem">+ {{ addLabel }}</button>
  </div>
</template>

<script setup lang="ts">
const props = withDefaults(defineProps<{
  items: any[]
  labelField?: string
  editableFields?: string[]
  addLabel?: string
  newItemTemplate?: Record<string, unknown>
}>(), {
  labelField: 'label',
  editableFields: () => ['label', 'to'],
  addLabel: 'Thêm mục',
  newItemTemplate: () => ({ label: '', to: '' }),
})

const emit = defineEmits<{
  'update:items': [items: any[]]
}>()

const { confirmDialog } = useConfirm()

const localItems = ref<any[]>([])
const editingIndex = ref<number | null>(null)

function itemKey(item: any, i: number): string {
  return `${item[props.labelField] || item.label || item.title || ''}-${i}`
}

function indexNumber(index: string | number): number {
  return typeof index === 'number' ? index : Number(index)
}

function indexLabel(index: string | number): number {
  return indexNumber(index) + 1
}

watch(() => props.items, (val) => {
  localItems.value = JSON.parse(JSON.stringify(val || []))
}, { immediate: true })

function emitUpdate() {
  emit('update:items', JSON.parse(JSON.stringify(localItems.value)))
}

function moveUp(i: number) {
  if (i <= 0) return
  const arr = [...localItems.value]
  ;[arr[i - 1], arr[i]] = [arr[i], arr[i - 1]]
  localItems.value = arr
  if (editingIndex.value === i) editingIndex.value = i - 1
  emitUpdate()
}

function moveDown(i: number) {
  if (i >= localItems.value.length - 1) return
  const arr = [...localItems.value]
  ;[arr[i], arr[i + 1]] = [arr[i + 1], arr[i]]
  localItems.value = arr
  if (editingIndex.value === i) editingIndex.value = i + 1
  emitUpdate()
}

async function removeItem(i: number) {
  if (!await confirmDialog('Xóa mục này?', { danger: true })) return
  localItems.value.splice(i, 1)
  editingIndex.value = null
  emitUpdate()
}

function addItem() {
  localItems.value.push(JSON.parse(JSON.stringify(props.newItemTemplate)))
  editingIndex.value = localItems.value.length - 1
  emitUpdate()
}

function toggleEdit(i: number) {
  editingIndex.value = editingIndex.value === i ? null : i
}

function updateField(i: number, field: string, val: string) {
  localItems.value[i][field] = val
  emitUpdate()
}

function updateChild(parentIdx: number, childIdx: number, field: string, val: string) {
  localItems.value[parentIdx].children[childIdx][field] = val
  emitUpdate()
}

function removeChild(parentIdx: number, childIdx: number) {
  localItems.value[parentIdx].children.splice(childIdx, 1)
  emitUpdate()
}

function addChild(parentIdx: number) {
  if (!localItems.value[parentIdx].children) {
    localItems.value[parentIdx].children = []
  }
  localItems.value[parentIdx].children.push({ label: '', to: '' })
  emitUpdate()
}
</script>
