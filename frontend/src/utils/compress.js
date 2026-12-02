/**
 * 从 JPEG 文件中读取 EXIF Orientation
 * @param {File} file
 * @returns {Promise<number>} orientation value (1-8, default 1)
 */
function getExifOrientation(file) {
  return new Promise((resolve) => {
    const reader = new FileReader()
    reader.onload = (e) => {
      const view = new DataView(e.target.result)
      if (view.getUint16(0, false) !== 0xFFD8) {
        resolve(1)
        return
      }
      const length = view.byteLength
      let offset = 2
      while (offset < length) {
        const marker = view.getUint16(offset, false)
        offset += 2
        if (marker === 0xFFE1) {
          const exif = view.getUint32(offset + 2, false)
          if (exif !== 0x45786966) {
            resolve(1)
            return
          }
          const tiffOffset = offset + 6
          const littleEndian = view.getUint16(tiffOffset, false) === 0x4949
          const ifdOffset = view.getUint32(tiffOffset + 4, littleEndian)
          const entries = view.getUint16(tiffOffset + ifdOffset, littleEndian)
          for (let i = 0; i < entries; i++) {
            const entryOffset = tiffOffset + ifdOffset + 2 + i * 12
            const tag = view.getUint16(entryOffset, littleEndian)
            if (tag === 0x0112) {
              const value = view.getUint16(entryOffset + 8, littleEndian)
              resolve(value)
              return
            }
          }
          resolve(1)
          return
        } else if ((marker & 0xFF00) !== 0xFF00) {
          break
        } else {
          offset += view.getUint16(offset, false)
        }
      }
      resolve(1)
    }
    reader.onerror = () => resolve(1)
    reader.readAsArrayBuffer(file.slice(0, 65536))
  })
}

/**
 * 压缩图片，返回压缩后的 File 对象
 * @param {File} file - 原始图片文件
 * @param {number} [maxSize=1024] - 最大文件大小（KB），默认 1MB
 * @param {number} [maxWidth=1920] - 最大宽度
 * @param {number} [quality=0.8] - JPEG 质量
 * @returns {Promise<File>}
 */
export function compressImage(file, maxSize = 1024, maxWidth = 1920, quality = 0.8) {
  return new Promise(async (resolve, reject) => {
    const orientation = await getExifOrientation(file)
    const reader = new FileReader()
    reader.onload = (e) => {
      const img = new Image()
      img.onload = () => {
        const canvas = document.createElement('canvas')
        let width = img.width
        let height = img.height

        if (orientation >= 5 && orientation <= 8) {
          ;[width, height] = [height, width]
        }

        if (width > maxWidth) {
          height = (height * maxWidth) / width
          width = maxWidth
        }

        canvas.width = width
        canvas.height = height
        const ctx = canvas.getContext('2d')

        if (orientation === 2) ctx.transform(-1, 0, 0, 1, width, 0)
        else if (orientation === 3) ctx.transform(-1, 0, 0, -1, width, height)
        else if (orientation === 4) ctx.transform(1, 0, 0, -1, 0, height)
        else if (orientation === 5) ctx.transform(0, 1, 1, 0, 0, 0)
        else if (orientation === 6) ctx.transform(0, 1, -1, 0, height, 0)
        else if (orientation === 7) ctx.transform(0, -1, -1, 0, height, width)
        else if (orientation === 8) ctx.transform(0, -1, 1, 0, 0, width)

        ctx.drawImage(img, 0, 0, width, height)

        canvas.toBlob(
          (blob) => {
            if (!blob) {
              reject(new Error('Compression failed'))
              return
            }
            const compressedFile = new File([blob], file.name, { type: 'image/jpeg' })
            resolve(compressedFile)
          },
          'image/jpeg',
          quality
        )
      }
      img.onerror = () => reject(new Error('Failed to load image'))
      img.src = e.target.result
    }
    reader.onerror = () => reject(new Error('Failed to read file'))
    reader.readAsDataURL(file)
  })
}
