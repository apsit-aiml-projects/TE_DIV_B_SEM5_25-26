import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { processFile } from "../api/imagetotext";
import UploadDropzone from "../components/UploadDropzone";

export default function Home({ setResult }) {
  const [file, setFile] = useState(null);
  const [enhance, setEnhance] = useState(true);
  const [language, setLanguage] = useState("en");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async () => {
    if (!file) {
      alert("Please select a file first!");
      return;
    }
    if (file.size > 100 * 1024 * 1024) {
      alert("File is too large! Max size = 100 MB");
      return;
    }
    setLoading(true);
    try {
      const data = await processFile(file, enhance, language);
      setResult(data);
      navigate("/result"); // ✅ go to Result page
    } catch (err) {
      console.error(err);
      alert("Processing failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container mx-auto py-6">
      <h2 className="text-2xl font-bold mb-6">Upload and Process</h2>

      <UploadDropzone
        file={file}
        setFile={setFile}
        enhance={enhance}
        setEnhance={setEnhance}
        language={language}
        setLanguage={setLanguage}
      />

      <div className="mt-6">
        <button
          className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50"
          onClick={handleSubmit}
          disabled={loading}
        >
          {loading ? "Processing..." : "Process"}
        </button>
      </div>
    </div>
  );
}
