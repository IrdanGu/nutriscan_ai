import { useDropzone } from 'react-dropzone'

export default function ImageUploader({ onDrop, previewUrl }) {
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': ['.jpg', '.jpeg', '.png', '.webp'] },
    maxFiles: 1,
    multiple: false,
  })

  return (
    <div>
      <div
        {...getRootProps()}
        className={`relative border-2 border-dashed rounded-2xl p-8 text-center cursor-pointer transition-colors ${
          isDragActive
            ? 'border-primary-500 bg-primary-50'
            : 'border-gray-200 hover:border-primary-400 hover:bg-gray-50'
        }`}
      >
        <input {...getInputProps()} />
        {previewUrl ? (
          <img
            src={previewUrl}
            alt="Preview"
            className="mx-auto max-h-64 rounded-xl object-contain"
          />
        ) : (
          <div className="space-y-3">
            <div className="text-5xl">📸</div>
            <p className="text-gray-600 font-medium">
              {isDragActive ? 'Drop your food photo here' : 'Drag & drop a food photo'}
            </p>
            <p className="text-sm text-gray-400">or click to browse — JPG, PNG, WebP up to 10MB</p>
          </div>
        )}
      </div>
    </div>
  )
}
