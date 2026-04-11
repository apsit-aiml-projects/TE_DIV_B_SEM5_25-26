import { useEffect } from "react";
import { useNavigate } from "react-router-dom";
import ResultTabs from "../components/ResultTabs";

export default function Result({ result, user, setModalOpen }) {
  const navigate = useNavigate();

  useEffect(() => {
    if (!result) navigate("/"); 
  }, [result, navigate]);

  if (!result) return null;

  const handleSave = () => {
    if (!user) {
      setModalOpen(true); // ask user to login/register
      return;
    }
    // send result to backend to save
    fetch("/api/saveResult", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ result, userId: user.id }),
    })
      .then(() => alert("Result saved successfully!"))
      .catch(() => alert("Failed to save result"));
  };

  return (
    <div className="container mx-auto py-6">
      <h2 className="text-xl font-bold mb-4">Results</h2>
      <ResultTabs result={result} />
      <div className="mt-6 flex justify-center gap-4">
        <button className="btn btn-primary" onClick={handleSave}>
          Save Result
        </button>
        <button className="btn btn-ghost" onClick={() => navigate("/")}>
          Back to Home
        </button>
      </div>
    </div>
  );
}
