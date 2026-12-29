<script setup lang="ts">
import type { Room, RoomCreate, RoomForm } from '~/types'

type RoomDialogForm = Omit<RoomCreate, 'amenities'> & { amenities: string }

// Создание категории и изменение цены, числа комнат, описания и доступности существующей.
const props = defineProps<{ room?: Room }>()
const emit = defineEmits<{ close: [], done: [], unauthorized: [] }>()

const { room } = props

const form = reactive<RoomDialogForm>({
  slug: room?.slug ?? '',
  name: room?.name ?? '',
  price_per_night: room?.price_per_night ?? 5000,
  capacity: room?.capacity ?? 2,
  area: room?.area ?? 20,
  room_count: room?.room_count ?? 1,
  amenities: room?.amenities.join('\n') ?? '',
  image: room?.image ?? '',
  description: room?.description ?? '',
  is_available: room?.is_available ?? true,
})

const dialog = ref<HTMLDialogElement | null>(null)
const imageFile = ref<File | null>(null)
const errors = ref<Record<string, string>>({})
const serverError = ref('')
const isSending = ref(false)

onMounted(() => dialog.value?.showModal())

function selectImage(event: Event): void {
  imageFile.value = (event.target as HTMLInputElement).files?.[0] ?? null
  delete errors.value.image
  serverError.value = ''
}

async function submit(): Promise<void> {
  errors.value = {}
  serverError.value = ''
  if (!room && !imageFile.value) {
    errors.value.image = 'Выберите фотографию номера'
    return
  }
  isSending.value = true
  try {
    if (imageFile.value) {
      const uploaded = await $fetch<{ image: string }>(`/api/admin/rooms/images?filename=${encodeURIComponent(imageFile.value.name)}`, {
        method: 'POST',
        body: imageFile.value,
      })
      form.image = uploaded.image
    }
    const body: RoomForm | RoomCreate = room
      ? {
          price_per_night: form.price_per_night,
          room_count: form.room_count,
          description: form.description.trim(),
          is_available: form.is_available,
          ...(imageFile.value ? { image: form.image } : {}),
        }
      : {
          ...form,
          slug: form.slug.trim(),
          name: form.name.trim(),
          description: form.description.trim(),
          amenities: form.amenities.split('\n').map(item => item.trim()).filter(Boolean),
        }
    await $fetch(room ? `/api/admin/rooms/${room.id}` : '/api/admin/rooms', {
      method: room ? 'PATCH' : 'POST',
      body,
    })
    emit('done')
  }
  catch (error) {
    if ((error as { statusCode?: number }).statusCode === 401) {
      emit('unauthorized')
      return
    }
    errors.value = apiFieldErrors(error)
    serverError.value = apiErrorMessage(error, 'Не удалось сохранить номер. Проверьте поля и попробуйте ещё раз.')
  }
  finally {
    isSending.value = false
  }
}
</script>

<template>
  <dialog ref="dialog" class="dialog" @close="emit('close')">
    <form novalidate @submit.prevent="submit">
      <h2>{{ room ? 'Номер «' + room.name + '»' : 'Новый номер' }}</h2>

      <template v-if="!room">
        <div class="field">
          <label for="room-name">Название</label>
          <input id="room-name" v-model="form.name" type="text" minlength="2" maxlength="120" placeholder="Пентхаус">
          <span v-if="errors.name" class="field__error">{{ errors.name }}</span>
        </div>

        <div class="field">
          <label for="room-slug">Код для адреса страницы</label>
          <input id="room-slug" v-model="form.slug" type="text" maxlength="60" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="penthouse">
          <span v-if="errors.slug" class="field__error">{{ errors.slug }}</span>
          <span v-else class="dialog__hint">Латинские буквы в нижнем регистре, цифры и «-». Должен быть уникальным.</span>
        </div>

        <div class="room-row">
          <div class="field">
            <label for="room-capacity">Количество гостей</label>
            <input id="room-capacity" v-model.number="form.capacity" type="number" inputmode="numeric" min="1">
            <span v-if="errors.capacity" class="field__error">{{ errors.capacity }}</span>
          </div>
          <div class="field">
            <label for="room-area">Площадь, м²</label>
            <input id="room-area" v-model.number="form.area" type="number" inputmode="numeric" min="1">
            <span v-if="errors.area" class="field__error">{{ errors.area }}</span>
          </div>
        </div>
      </template>

      <div class="field">
        <label for="room-price">Цена за ночь, ₽</label>
        <input id="room-price" v-model.number="form.price_per_night" type="number" inputmode="numeric" min="1">
        <span v-if="errors.price_per_night" class="field__error">{{ errors.price_per_night }}</span>
      </div>

      <div class="field">
        <label for="room-count">Количество комнат</label>
        <input id="room-count" v-model.number="form.room_count" type="number" inputmode="numeric" min="1" max="20">
        <span v-if="errors.room_count" class="field__error">{{ errors.room_count }}</span>
      </div>

      <div class="field">
        <label for="room-description">Описание</label>
        <textarea id="room-description" v-model="form.description" rows="6" maxlength="2000" />
        <span v-if="errors.description" class="field__error">{{ errors.description }}</span>
      </div>

      <template v-if="!room">
        <div class="field">
          <label for="room-amenities">Удобства</label>
          <textarea id="room-amenities" v-model="form.amenities" rows="4" placeholder="Двуспальная кровать&#10;Wi-Fi&#10;Кондиционер" />
          <span v-if="errors.amenities" class="field__error">{{ errors.amenities }}</span>
          <span v-else class="dialog__hint">Каждое удобство — с новой строки.</span>
        </div>

      </template>

      <div class="field">
        <label for="room-image">Фотография номера</label>
        <img v-if="form.image && !imageFile" class="room-preview" :src="form.image" alt="Текущая фотография номера">
        <input id="room-image" type="file" accept=".avif,.jpg,.jpeg,.png,.webp,image/avif,image/jpeg,image/png,image/webp" @change="selectImage">
        <span v-if="errors.image" class="field__error">{{ errors.image }}</span>
        <span v-else-if="imageFile" class="dialog__hint">Выбран файл: {{ imageFile.name }}</span>
        <span v-else class="dialog__hint">AVIF, JPEG, PNG или WebP, до 5 МБ. При создании фотография обязательна.</span>
      </div>

      <label class="checkbox">
        <input v-model="form.is_available" type="checkbox">
        <span>Номер можно бронировать</span>
      </label>
      <span class="dialog__hint">
        Если снять галочку, новые брони станут недоступны, а уже оформленные останутся без изменений.
      </span>

      <p v-if="serverError" class="notice notice--error">{{ serverError }}</p>

      <div class="dialog__actions">
        <button class="button button--ghost" type="button" :disabled="isSending" @click="dialog?.close()">
          Назад
        </button>
        <button class="button" type="submit" :disabled="isSending">
          {{ isSending ? 'Сохраняем…' : room ? 'Сохранить' : 'Создать' }}
        </button>
      </div>
    </form>
  </dialog>
</template>

<style scoped>
.room-row {
  display: grid;
  gap: var(--space-2);
}

.room-preview {
  width: 100%;
  max-height: 180px;
  border-radius: calc(var(--radius) / 2);
  object-fit: cover;
}

@media (min-width: 640px) {
  .room-row {
    grid-template-columns: 1fr 1fr;
  }
}
</style>
