<template>
  <div class="region-picker">
    <div class="field">
      <label>省份</label>
      <select v-model="prov" @change="onProvChange">
        <option value="">请选择省份</option>
        <option v-for="p in provinces" :key="p.value" :value="p.value">{{ p.label }}</option>
      </select>
    </div>
    <div class="field">
      <label>城市</label>
      <select v-model="city" @change="onCityChange" :disabled="!prov">
        <option value="">请选择城市</option>
        <option v-for="c in cityList" :key="c.value" :value="c.value">{{ c.label }}</option>
      </select>
    </div>
    <div class="field">
      <label>区/县</label>
      <select v-model="area" @change="onAreaChange" :disabled="!city">
        <option value="">请选择区/县</option>
        <option v-for="a in areaList" :key="a.value" :value="a.value">{{ a.label }}</option>
      </select>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { regionData } from 'element-china-area-data'

const props = defineProps<{
  province?: string
  city?: string
  region?: string
}>()

const emit = defineEmits(['update:province', 'update:city', 'update:region'])

const prov = ref('')
const city = ref('')
const area = ref('')

// 完整省列表
const provinces = regionData.map((p: any) => ({ value: p.value, label: p.label }))

// 根据选中的省找市列表
const cityList = computed(() => {
  const p = regionData.find((p: any) => p.value === prov.value)
  return (p?.children || []).map((c: any) => ({ value: c.value, label: c.label }))
})

// 根据选中的市找区列表
const areaList = computed(() => {
  const p = regionData.find((p: any) => p.value === prov.value)
  const c = (p?.children || []).find((c: any) => c.value === city.value)
  return (c?.children || []).map((a: any) => ({ value: a.value, label: a.label }))
})

// 初始化：如果有初始值，回填下拉
watch(() => [props.province, props.city, props.region], () => {
  if (props.province && !prov.value) {
    // 在省列表中查找
    const found = provinces.find(p => p.label === props.province)
    if (found) {
      prov.value = found.value
      // 等 cityList 更新后再填市
      setTimeout(() => {
        if (props.city) {
          const cFound = cityList.value.find(c => c.label === props.city)
          if (cFound) {
            city.value = cFound.value
            setTimeout(() => {
              if (props.region) {
                const aFound = areaList.value.find(a => a.label === props.region)
                if (aFound) area.value = aFound.value
              }
            }, 0)
          }
        }
      }, 0)
    }
  }
}, { immediate: true })

function onProvChange() {
  city.value = ''
  area.value = ''
  const p = provinces.find(p => p.value === prov.value)
  emit('update:province', p?.label || '')
  emit('update:city', '')
  emit('update:region', '')
}

function onCityChange() {
  area.value = ''
  const c = cityList.value.find(c => c.value === city.value)
  emit('update:city', c?.label || '')
  emit('update:region', '')
}

function onAreaChange() {
  const a = areaList.value.find(a => a.value === area.value)
  emit('update:region', a?.label || '')
}
</script>

<style scoped>
.region-picker {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 10px;
}
.field { display: flex; flex-direction: column; gap: 4px; }
.field label { font-size: 12px; color: #888; font-weight: 500; }
.field select {
  padding: 9px 12px;
  border: 1px solid #e0e0e0;
  border-radius: 6px;
  font-size: 14px;
  outline: none;
  background: #fff;
  cursor: pointer;
  width: 100%;
}
.field select:focus { border-color: #ff4757; }
.field select:disabled { background: #f5f5f5; color: #999; cursor: not-allowed; }
</style>
