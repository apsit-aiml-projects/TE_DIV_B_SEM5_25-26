export default function UploadDropzone({ file, setFile, enhance, setEnhance, language, setLanguage }) {
  return (
    <div className="space-y-4">
      {/* Upload box */}
      <div className="border-2 border-dashed rounded-lg p-6 text-center bg-white">
        <input
          type="file"
          accept=".png,.jpg,.jpeg,.pdf"
          className="hidden"
          id="file-upload"
          onChange={(e) => setFile(e.target.files[0])}
        />
        <label
          htmlFor="file-upload"
          className="cursor-pointer text-gray-500 block"
        >
          Drag & drop image/PDF here <br />
          <span className="text-sm">or click to choose a file (max 100 MB)</span>
        </label>
        {file && (
          <p className="mt-2 text-sm text-gray-700">
            Selected: <strong>{file.name}</strong>
          </p>
        )}
      </div>

      {/* Enhance + Target Language */}
      <div className="flex items-center justify-between p-4 bg-white border rounded-lg">
        <label className="flex items-center space-x-2">
          <input
            type="checkbox"
            checked={enhance}
            onChange={(e) => setEnhance(e.target.checked)}
          />
          <span>Enhance image</span>
        </label>

        <div>
          <label className="mr-2">Target language</label>
          <select
            className="border rounded p-1"
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
          >
            <option value="en">English</option>
            <option value="hi">हिंदी</option>
            <option value="mr">मराठी</option>
          </select>
        </div>
      </div>
    </div>
  );
}
