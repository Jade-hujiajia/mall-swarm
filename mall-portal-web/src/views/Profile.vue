<template>
  <div class="container" style="padding-top: 24px;">
    <h1 style="font-size: 24px; margin-bottom: 24px;">👤 个人信息</h1>

    <div v-if="!userStore.isLoggedIn" style="text-align: center; padding: 80px;">
      <p style="font-size: 18px; color: #999; margin-bottom: 16px;">请先登录</p>
      <router-link to="/login" class="btn btn-primary">去登录</router-link>
    </div>

    <div v-else style="display: flex; gap: 24px; flex-wrap: wrap;">
      <!-- 左侧：基本信息 -->
      <div style="flex: 1; min-width: 300px;">
        <div class="section-card">
          <h3>📋 基本信息</h3>
          <div class="info-row">
            <span class="info-label">用户名</span>
            <span>{{ userStore.user?.username || '--' }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">手机号</span>
            <span>{{ userStore.user?.phone || '--' }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">注册时间</span>
            <span>{{ userStore.user?.createTime || '--' }}</span>
          </div>
        </div>
      </div>

      <!-- 右侧：收货地址 -->
      <div style="flex: 2; min-width: 400px;">
        <div class="section-card">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
            <h3 style="margin: 0;">📍 收货地址</h3>
            <button class="btn btn-primary" @click="showAddForm = true" v-if="!showAddForm && !editingId">+ 新增地址</button>
          </div>

          <!-- 新增/编辑表单 -->
          <div v-if="showAddForm || editingId" class="address-form">
            <h4>{{ editingId ? '编辑地址' : '新增地址' }}</h4>
            <div class="form-grid">
              <div class="field">
                <label>收货人</label>
                <input v-model="form.name" placeholder="姓名">
              </div>
              <div class="field">
                <label>手机号</label>
                <input v-model="form.phoneNumber" placeholder="11位手机号" maxlength="11">
              </div>
              <div class="field">
                <label>邮编</label>
                <input v-model="form.postCode" placeholder="邮政编码">
              </div>
              <RegionPicker
                :province="form.province"
                :city="form.city"
                :region="form.region"
                @update:province="form.province = $event"
                @update:city="form.city = $event"
                @update:region="form.region = $event"
              />
              <div class="field" style="grid-column: span 2;">
                <label>详细地址</label>
                <input v-model="form.detailAddress" placeholder="街道、门牌号等">
              </div>
              <div class="field">
                <label style="display: flex; align-items: center; gap: 8px; cursor: pointer;">
                  <input type="checkbox" v-model="form.defaultStatus" :true-value="1" :false-value="0">
                  设为默认地址
                </label>
              </div>
            </div>
            <div style="display: flex; gap: 8px; margin-top: 12px;">
              <button class="btn btn-primary" @click="saveAddress" :disabled="saving">
                {{ saving ? '保存中...' : '保存' }}
              </button>
              <button class="btn-cancel" @click="cancelForm">取消</button>
            </div>
            <div v-if="formError" style="color: #ff4757; margin-top: 8px; font-size: 13px;">{{ formError }}</div>
          </div>

          <!-- 地址列表 -->
          <div v-if="loading" style="text-align: center; padding: 30px; color: #999;">加载中...</div>
          <div v-else-if="addresses.length === 0" style="text-align: center; padding: 40px; color: #999;">
            📭 还没有收货地址，点击上方按钮添加
          </div>
          <div v-else>
            <div v-for="addr in addresses" :key="addr.id" class="address-item" :class="{ 'is-default': addr.defaultStatus === 1 }">
              <div style="flex: 1;">
                <div style="font-weight: 600; margin-bottom: 4px;">
                  {{ addr.name }}
                  <span style="font-size: 13px; color: #888; font-weight: 400; margin-left: 8px;">{{ addr.phoneNumber }}</span>
                  <span v-if="addr.defaultStatus === 1" class="tag-default">默认</span>
                </div>
                <div style="font-size: 13px; color: #666;">
                  {{ addr.province }} {{ addr.city }} {{ addr.region }} {{ addr.detailAddress }}
                </div>
              </div>
              <div style="display: flex; gap: 8px;">
                <button class="btn-text" @click="editAddress(addr)">编辑</button>
                <button class="btn-text" style="color: #ff4757;" @click="delAddress(addr)">删除</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useUserStore } from '../stores/user'
import { getAddressList, addAddress, updateAddress, deleteAddress, type Address } from '../apis/profile'
import RegionPicker from '../components/RegionPicker.vue'

const userStore = useUserStore()
const addresses = ref<Address[]>([])
const loading = ref(true)

const showAddForm = ref(false)
const editingId = ref<number | null>(null)
const saving = ref(false)
const formError = ref('')

const form = reactive<Address>({
  name: '',
  phoneNumber: '',
  defaultStatus: 0,
  postCode: '',
  province: '',
  city: '',
  region: '',
  detailAddress: ''
})

async function loadAddresses() {
  loading.value = true
  try {
    const res: any = await getAddressList()
    addresses.value = res.data || []
  } catch {} finally { loading.value = false }
}

function resetForm() {
  form.name = ''; form.phoneNumber = ''; form.defaultStatus = 0
  form.postCode = ''; form.province = ''; form.city = ''
  form.region = ''; form.detailAddress = ''
  formError.value = ''
}

function cancelForm() {
  showAddForm.value = false
  editingId.value = null
  resetForm()
}

function editAddress(addr: Address) {
  editingId.value = addr.id!
  showAddForm.value = false
  Object.assign(form, addr)
}

async function saveAddress() {
  if (!form.name || !form.phoneNumber || !form.detailAddress) {
    formError.value = '请填写收货人、手机号和详细地址'
    return
  }
  if (!/^1[3-9]\d{9}$/.test(form.phoneNumber)) {
    formError.value = '手机号格式不正确'
    return
  }
  saving.value = true; formError.value = ''
  try {
    if (editingId.value) {
      await updateAddress(editingId.value, { ...form })
    } else {
      await addAddress({ ...form })
    }
    cancelForm()
    await loadAddresses()
  } catch (e: any) {
    formError.value = e?.message || '保存失败'
  } finally { saving.value = false }
}

async function delAddress(addr: Address) {
  if (!confirm('确定删除这个地址吗？')) return
  try {
    await deleteAddress(addr.id!)
    await loadAddresses()
  } catch {}
}

onMounted(loadAddresses)
</script>

<style scoped>
.section-card {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 1px 4px rgba(0,0,0,.06);
  margin-bottom: 16px;
}

.section-card h3 { font-size: 17px; margin-bottom: 16px; }

.info-row {
  display: flex;
  padding: 12px 0;
  border-bottom: 1px solid #f5f5f5;
  font-size: 14px;
}

.info-label { width: 80px; color: #888; flex-shrink: 0; }

.address-item {
  display: flex;
  align-items: center;
  padding: 14px;
  border: 1px solid #f0f0f0;
  border-radius: 8px;
  margin-bottom: 10px;
  transition: border-color .2s;
}

.address-item.is-default { border-color: #ff4757; background: #fff5f5; }

.tag-default {
  display: inline-block;
  background: #ff4757;
  color: #fff;
  font-size: 11px;
  padding: 1px 6px;
  border-radius: 4px;
  margin-left: 6px;
  vertical-align: middle;
}

.btn-text {
  background: none;
  border: none;
  color: #4096ff;
  cursor: pointer;
  font-size: 13px;
  padding: 4px 8px;
}

.btn-cancel {
  padding: 10px 24px;
  border: 1px solid #ddd;
  border-radius: 6px;
  background: #fff;
  cursor: pointer;
  font-size: 14px;
}

.address-form {
  background: #fafafa;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.address-form h4 { margin-bottom: 12px; font-size: 15px; }

.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.field { display: flex; flex-direction: column; gap: 4px; }
.field label { font-size: 12px; color: #888; font-weight: 500; }
.field input {
  padding: 9px 12px;
  border: 1px solid #e0e0e0;
  border-radius: 6px;
  font-size: 14px;
  outline: none;
  width: 100%;
  box-sizing: border-box;
}
.field input:focus { border-color: #ff4757; }
</style>