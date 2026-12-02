<template>
  <AdminLayout active="articles">
    <el-card class="form-card">
        <template #header>
          <h3>{{ isEdit ? '编辑文章' : '创建文章' }}</h3>
        </template>
        <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
          <el-form-item label="标题" prop="title">
            <el-input v-model="form.title" placeholder="请输入文章标题" />
          </el-form-item>
          <el-form-item label="别名" prop="slug">
            <el-input v-model="form.slug" placeholder="请输入文章别名（URL友好）" />
          </el-form-item>
          <el-form-item label="封面图">
            <div class="cover-upload">
              <el-upload
                action="/api/upload/image/"
                :headers="{ Authorization: `Bearer ${authStore.accessToken}` }"
                :show-file-list="false"
                :on-success="handleCoverUploadSuccess"
                :on-error="handleCoverUploadError"
                accept="image/*"
              >
                <el-button type="primary" plain>上传封面图</el-button>
              </el-upload>
              <el-input
                v-model="form.cover_image"
                placeholder="或输入封面图URL"
                style="margin-top: 8px"
              />
              <div v-if="form.cover_image" class="cover-preview">
                <img :src="form.cover_image" alt="封面预览" />
              </div>
            </div>
          </el-form-item>
          <el-form-item label="分类" prop="category">
            <el-select v-model="form.category" placeholder="请选择分类" clearable>
              <el-option
                v-for="cat in categories"
                :key="cat.id"
                :label="cat.name"
                :value="cat.id"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="标签">
            <el-select v-model="form.tags" multiple placeholder="请选择标签" clearable>
              <el-option
                v-for="tag in tags"
                :key="tag.id"
                :label="tag.name"
                :value="tag.id"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="摘要" prop="summary">
            <el-input
              v-model="form.summary"
              type="textarea"
              :rows="3"
              maxlength="500"
              show-word-limit
              placeholder="请输入文章摘要"
            />
          </el-form-item>
          <el-form-item label="内容" prop="content" class="content-editor">
            <div class="article-editor">
              <ckeditor
                v-model="form.content"
                :editor="ClassicEditor"
                :config="editorConfig"
                :disabled="loading"
                @ready="onEditorReady"
                @error="onEditorError"
              />
            </div>
          </el-form-item>
          <el-form-item label="状态">
            <el-select v-model="form.status">
              <el-option label="草稿" value="draft" />
              <el-option label="已发布" value="published" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSubmit" :loading="loading">
              {{ isEdit ? '保存修改' : '创建文章' }}
            </el-button>
            <el-button @click="handleCancel">取消</el-button>
          </el-form-item>
        </el-form>
      </el-card>
  </AdminLayout>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'
import axios_instance from '@/api/axios_instance'

// CKEditor 5 经典构建（依赖已在 package.json 中声明）
import { Ckeditor } from '@ckeditor/ckeditor5-vue'
import ClassicEditor from '@ckeditor/ckeditor5-build-classic'
import '@ckeditor/ckeditor5-build-classic/build/translations/zh-cn.js'
import AdminLayout from '@/components/AdminLayout.vue'

/**
 * CKEditor 图片上传适配器
 * 将编辑器内粘贴/拖入的图片上传到后端 /api/upload/image/
 * （经典构建内置 FileRepository，只需在 ready 时注入，无需安装额外插件）
 */
class BlogImageUploadAdapter {
  constructor(loader, token) {
    this.loader = loader
    this.token = token
  }

  upload() {
    return this.loader.file.then(
      (file) =>
        new Promise((resolve, reject) => {
          this._initRequest()
          this._initListeners(resolve, reject, file)
          this._sendRequest(file)
        })
    )
  }

  abort() {
    if (this.xhr) this.xhr.abort()
  }

  _initRequest() {
    const xhr = (this.xhr = new XMLHttpRequest())
    xhr.open('POST', '/api/upload/image/', true)
    xhr.responseType = 'json'
    if (this.token) {
      xhr.setRequestHeader('Authorization', `Bearer ${this.token}`)
    }
  }

  _initListeners(resolve, reject, file) {
    const { xhr, loader } = this
    const genericErrorText = `图片上传失败：${file.name}`

    xhr.addEventListener('error', () => reject(genericErrorText))
    xhr.addEventListener('abort', () => reject())
    xhr.addEventListener('load', () => {
      const response = xhr.response
      if (!response || xhr.status < 200 || xhr.status >= 300 || response.error) {
        return reject(response && response.error ? response.error : genericErrorText)
      }
      // CKEditor 约定：resolve 一个包含 default 图片地址的对象
      resolve({ default: response.url })
    })

    if (xhr.upload) {
      xhr.upload.addEventListener('progress', (evt) => {
        if (evt.lengthComputable) {
          loader.uploadTotal = evt.total
          loader.uploaded = evt.loaded
        }
      })
    }
  }

  _sendRequest(file) {
    const data = new FormData()
    data.append('file', file)
    this.xhr.send(data)
  }
}

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const formRef = ref(null)
const loading = ref(false)
const categories = ref([])
const tags = ref([])

const isEdit = computed(() => !!route.params.id)

const form = reactive({
  title: '',
  slug: '',
  category: null,
  tags: [],
  summary: '',
  content: '',
  cover_image: '',
  status: 'draft'
})

// 仅使用经典构建内置插件对应的工具栏按钮
const editorConfig = {
  language: 'zh-cn',
  toolbar: {
    items: [
      'undo', 'redo',
      '|', 'heading',
      '|', 'bold', 'italic',
      '|', 'link', 'uploadImage', 'insertTable', 'blockQuote', 'mediaEmbed',
      '|', 'bulletedList', 'numberedList', 'outdent', 'indent'
    ],
    shouldNotGroupWhenFull: true
  },
  heading: {
    options: [
      { model: 'paragraph', title: '正文', class: 'ck-heading_paragraph' },
      { model: 'heading1', view: 'h1', title: '标题 1', class: 'ck-heading_heading1' },
      { model: 'heading2', view: 'h2', title: '标题 2', class: 'ck-heading_heading2' },
      { model: 'heading3', view: 'h3', title: '标题 3', class: 'ck-heading_heading3' }
    ]
  },
  image: {
    toolbar: [
      'imageStyle:inline',
      'imageStyle:block',
      'imageStyle:side',
      '|',
      'toggleImageCaption',
      'imageTextAlternative'
    ]
  },
  table: {
    contentToolbar: ['tableColumn', 'tableRow', 'mergeTableCells']
  }
}

// 判断富文本内容是否为空（编辑器空内容为 <p>&nbsp;</p> 之类）
const isContentEmpty = (html) => {
  if (!html) return true
  const text = html
    .replace(/<[^>]*>/g, '')
    .replace(/&nbsp;/g, '')
    .trim()
  return text.length === 0
}

const rules = {
  title: [{ required: true, message: '请输入文章标题', trigger: 'blur' }],
  slug: [{ required: true, message: '请输入文章别名', trigger: 'blur' }],
  summary: [{ required: true, message: '请输入文章摘要', trigger: 'blur' }],
  content: [
    {
      validator: (rule, value, callback) => {
        if (isContentEmpty(value)) {
          callback(new Error('请输入文章内容'))
        } else {
          callback()
        }
      },
      trigger: 'change'
    }
  ]
}

const onEditorReady = (editor) => {
  // 注入自定义图片上传适配器
  editor.plugins.get('FileRepository').createUploadAdapter = (loader) => {
    return new BlogImageUploadAdapter(loader, authStore.accessToken)
  }
}

const onEditorError = (error) => {
  console.error('CKEditor error:', error)
  ElMessage.error('编辑器初始化失败')
}

const fetchCategories = async () => {
  try {
    const response = await axios_instance.get('/categories/')
    categories.value = response.data.results || response.data
  } catch (error) {
    console.error('Fetch categories error:', error)
  }
}

const fetchTags = async () => {
  try {
    const response = await axios_instance.get('/tags/')
    tags.value = response.data.results || response.data
  } catch (error) {
    console.error('Fetch tags error:', error)
  }
}

const fetchArticle = async (id) => {
  try {
    const response = await axios_instance.get(`/articles/${id}/`)
    const article = response.data
    form.title = article.title
    form.slug = article.slug
    form.category = article.category?.id || null
    form.tags = article.tags?.map((t) => t.id) || []
    form.summary = article.summary
    form.content = article.content
    form.cover_image = article.cover_image || ''
    form.status = article.status
  } catch (error) {
    console.error('Fetch article error:', error)
    ElMessage.error('获取文章详情失败')
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    // 空字符串封面会被 ImageField 拒绝，提交前剔除
    const data = { ...form }
    if (!data.cover_image) {
      delete data.cover_image
    }
    if (isEdit.value) {
      await axios_instance.put(`/articles/${route.params.id}/`, data)
      ElMessage.success('文章更新成功')
    } else {
      await axios_instance.post('/articles/', data)
      ElMessage.success('文章创建成功')
    }
    router.push('/admin/articles')
  } catch (error) {
    ElMessage.error(isEdit.value ? '更新失败' : '创建失败')
  } finally {
    loading.value = false
  }
}

const handleCancel = () => {
  router.push('/admin/articles')
}

const handleCoverUploadSuccess = (response) => {
  form.cover_image = response.url
  ElMessage.success('封面上传成功')
}

const handleCoverUploadError = () => {
  ElMessage.error('封面上传失败')
}

onMounted(() => {
  if (!authStore.isAuthenticated || !authStore.isAdmin) {
    router.push('/login')
    return
  }
  fetchCategories()
  fetchTags()
  if (isEdit.value) {
    fetchArticle(route.params.id)
  }
})
</script>

<style scoped>
.form-card {
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-md);
  animation: fade-up 0.5s ease both;
}

.form-card :deep(.el-card__header) h3 {
  margin: 0;
}

/* ========== CKEditor 样式定制 ========== */
.content-editor :deep(.el-form-item__content) {
  display: block;
}

.article-editor {
  width: 100%;
}

.article-editor :deep(.ck.ck-editor) {
  width: 100%;
}

.article-editor :deep(.ck-editor__editable) {
  min-height: 460px;
  max-height: 640px;
  line-height: 1.8;
}

.article-editor :deep(.ck.ck-editor__main .ck-editor__editable.ck-focused:not(.ck-editor__nested-editable)) {
  border-color: var(--brand-primary);
  box-shadow: 0 0 0 1px var(--brand-primary);
}

.article-editor :deep(.ck.ck-button:not(.ck-disabled):hover),
.article-editor :deep(.ck.ck-button.ck-on),
.article-editor :deep(.ck.ck-dropdown__button:not(.ck-disabled):hover) {
  color: var(--brand-primary);
}

.article-editor :deep(.ck.ck-toolbar) {
  border-radius: var(--radius-sm) var(--radius-sm) 0 0;
}

.article-editor :deep(.ck.ck-editor__main .ck-editor__editable) {
  border-radius: 0 0 var(--radius-sm) var(--radius-sm);
}

/* 编辑器正文排版 */
.article-editor :deep(.ck-content h1) {
  font-size: 1.75em;
}
.article-editor :deep(.ck-content h2) {
  font-size: 1.4em;
}
.article-editor :deep(.ck-content h3) {
  font-size: 1.2em;
}
.article-editor :deep(.ck-content blockquote) {
  border-left: 4px solid var(--brand-primary);
  background: var(--brand-gradient-soft);
  padding: 0.75rem 1rem;
}

.cover-preview {
  margin-top: 8px;
}

.cover-preview img {
  max-width: 200px;
  max-height: 150px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--line);
}
</style>
