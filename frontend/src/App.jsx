
import { useEffect, useRef, useState } from "react";
import axios from "axios";
import {
  Activity,
  AlertCircle,
  ArrowUpRight,
  Bot,
  CheckCircle2,
  Database,
  FileText,
  FolderOpen,
  MessageSquare,
  Plus,
  Send,
  Sparkles,
  UploadCloud,
  UserRound,
  X,
} from "lucide-react";
import "./App.css";

const API = "http://127.0.0.1:8000";

function App() {
  const [backendStatus, setBackendStatus] = useState("Checking...");
  const [uploadedDocuments, setUploadedDocuments] = useState([]);
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Welcome to your RAG workspace! Upload a PDF or TXT document, then ask me anything about its contents.",
    },
  ]);
  const [question, setQuestion] = useState("");
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState("");
  const fileInputRef = useRef(null);
  const chatEndRef = useRef(null);

  const loadDocuments = async () => {
    try {
      const response = await axios.get(`${API}/documents`);
      setUploadedDocuments(
        (response.data.documents || []).map((document) => ({
          id: document.document_id,
          name: document.filename,
          chunks: document.chunks,
        }))
      );
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Could not load indexed documents. Please check the backend."
      );
    }
  };

  useEffect(() => {
    checkBackend();
    loadDocuments();
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const checkBackend = async () => {
    try {
      await axios.get(`${API}/api/v1/health`);
      setBackendStatus("Connected");
    } catch {
      setBackendStatus("Offline");
    }
  };

  const handleFileChange = (event) => {
    const file = event.target.files?.[0];
    if (!file) return;

    const extension = file.name.split(".").pop().toLowerCase();

    if (!["pdf", "txt"].includes(extension)) {
      setError("Please select a PDF or TXT file.");
      setSelectedFile(null);
      return;
    }

    setError("");
    setSelectedFile(file);
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setError("Please select a document first.");
      return;
    }

    setUploading(true);
    setError("");

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      const response = await axios.post(`${API}/upload`, formData);

      await loadDocuments();

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: `Your document "${selectedFile.name}" has been uploaded. You can now ask questions about it.`,
        },
      ]);

      setSelectedFile(null);
      if (fileInputRef.current) fileInputRef.current.value = "";
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Document upload failed. Please check your backend."
      );
    } finally {
      setUploading(false);
    }
  };

  const handleAskQuestion = async (event) => {
    event?.preventDefault();

    const currentQuestion = question.trim();

    if (!currentQuestion || asking) return;

    setMessages((previous) => [
      ...previous,
      { role: "user", text: currentQuestion },
    ]);

    setQuestion("");
    setAsking(true);
    setError("");

    try {
      const response = await axios.post(`${API}/api/v1/chat/ask`, {
        question: currentQuestion,
        top_k: 5,
      });

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text:
            response.data.answer ||
            "I could not generate an answer from the documents.",
          sources: response.data.sources || [],
          totalResults: response.data.total_results || 0,
        },
      ]);
    } catch (err) {
      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text:
            err.response?.data?.detail ||
            "Something went wrong while generating the answer. Please try again.",
          isError: true,
        },
      ]);
    } finally {
      setAsking(false);
    }
  };

  const handleNewChat = () => {
    setMessages([
      {
        role: "assistant",
        text: "New conversation started. Ask me anything about your uploaded documents.",
      },
    ]);
    setError("");
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Sparkles size={21} />
          </div>
          <div>
            <h2>RAG Lab</h2>
            <span>Answer Quality</span>
          </div>
        </div>

        <button className="new-chat-button" onClick={handleNewChat}>
          <Plus size={18} />
          <span>New Chat</span>
        </button>

        <div className="sidebar-section">
          <p className="sidebar-label">WORKSPACE</p>

          <button className="nav-item active">
            <MessageSquare size={18} />
            <span>Chat</span>
          </button>

          <button
            className="nav-item"
            onClick={() =>
              document
                .getElementById("documents-section")
                ?.scrollIntoView({ behavior: "smooth" })
            }
          >
            <FolderOpen size={18} />
            <span>Documents</span>
          </button>

          <button
  className="nav-item"
  onClick={() =>
    document
      .getElementById("evaluation-section")
      ?.scrollIntoView({ behavior: "smooth" })
  }
>
  <Activity size={18} />
  <span>Evaluation</span>
</button>
        </div>

        <div className="sidebar-bottom">
          <div className="workspace-profile">
            <div className="profile-avatar">A</div>
            <div className="profile-info">
              <strong>My Workspace</strong>
              <span>Personal account</span>
            </div>
            <ArrowUpRight size={16} />
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="topbar-title">
            <div className="mobile-brand-icon">
              <Sparkles size={19} />
            </div>
            <div>
              <h3>RAG Assistant</h3>
              <p>Your intelligent document workspace</p>
            </div>
          </div>

          <div
            className={`backend-status ${
              backendStatus === "Connected" ? "online" : "offline"
            }`}
          >
            <span className="status-dot" />
            Backend: {backendStatus}
          </div>
        </header>

        <div className="page-container">
          <section className="welcome-section">
            <div className="welcome-content">
              <div className="eyebrow">
                <Sparkles size={14} />
                AI-POWERED KNOWLEDGE WORKSPACE
              </div>

              <h1>
                RAG Answer
                <span> Quality Lab</span>
              </h1>

              <p>
                Upload your documents and ask questions. Get intelligent,
                context-grounded answers from your own knowledge base.
              </p>
            </div>

            <div className="welcome-art">
              <div className="art-circle circle-one" />
              <div className="art-circle circle-two" />
              <div className="art-icon">
                <Database size={43} />
              </div>
              <div className="art-sparkle sparkle-one">
                <Sparkles size={17} />
              </div>
              <div className="art-sparkle sparkle-two">
                <Sparkles size={12} />
              </div>
            </div>
          </section>

          <section className="stats-grid" id="stats-section">
            <div className="stat-card">
              <div className="stat-icon purple">
                <FileText size={20} />
              </div>
              <div>
                <span>Indexed Documents</span>
                <h2>{uploadedDocuments.length}</h2>
              </div>
              <div className="stat-decoration">DOCS</div>
            </div>

            <div className="stat-card">
              <div className="stat-icon blue">
                <Database size={20} />
              </div>
              <div>
                <span>Retrieved Sources</span>
                <h2>
                  {messages.reduce(
                    (total, message) =>
                      total + (message.sources?.length || 0),
                    0
                  )}
                </h2>
              </div>
              <div className="stat-decoration">RAG</div>
            </div>

            <div className="stat-card">
              <div className="stat-icon green">
                <Activity size={20} />
              </div>
              <div>
                <span>Backend Status</span>
                <h2 className="status-text">{backendStatus}</h2>
              </div>
              <div className="stat-decoration">
                {backendStatus === "Connected" ? (
                  <CheckCircle2 size={23} />
                ) : (
                  <AlertCircle size={23} />
                )}
              </div>
            </div>
          </section>

          <section className="workspace-grid">
            <div className="panel document-panel" id="documents-section">
              <div className="panel-heading">
                <div>
                  <div className="section-icon">
                    <FolderOpen size={19} />
                  </div>
                  <h3>Knowledge Base</h3>
                  <p>Add documents to your knowledge base</p>
                </div>
                <span className="panel-tag">UPLOAD</span>
              </div>

              <div
                className={`upload-zone ${selectedFile ? "has-file" : ""}`}
                onClick={() => fileInputRef.current?.click()}
                onDragOver={(event) => event.preventDefault()}
                onDrop={(event) => {
                  event.preventDefault();
                  const file = event.dataTransfer.files?.[0];
                  if (file) {
                    const extension = file.name.split(".").pop().toLowerCase();
                    if (["pdf", "txt"].includes(extension)) {
                      setSelectedFile(file);
                      setError("");
                    } else {
                      setError("Please select a PDF or TXT file.");
                    }
                  }
                }}
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf,.txt"
                  onChange={handleFileChange}
                  hidden
                />

                <div className="upload-icon">
                  <UploadCloud size={27} />
                </div>

                {selectedFile ? (
                  <>
                    <h4>{selectedFile.name}</h4>
                    <p>Document selected and ready to upload</p>
                  </>
                ) : (
                  <>
                    <h4>Drop your document here</h4>
                    <p>or click to browse files</p>
                  </>
                )}

                <span className="format-label">
                  <FileText size={13} />
                  PDF and TXT files supported
                </span>
              </div>

              {error && (
                <div className="error-message">
                  <AlertCircle size={15} />
                  {error}
                  <button onClick={() => setError("")} aria-label="Dismiss">
                    <X size={14} />
                  </button>
                </div>
              )}

              <button
                className="upload-button"
                onClick={handleUpload}
                disabled={!selectedFile || uploading}
              >
                {uploading ? (
                  <>
                    <span className="loader" />
                    Uploading document...
                  </>
                ) : (
                  <>
                    <UploadCloud size={17} />
                    Upload Document
                  </>
                )}
              </button>

              <div className="uploaded-list">
                <div className="list-heading">
                  <h4>Indexed Documents</h4>
                  <span>{uploadedDocuments.length}</span>
                </div>

                {uploadedDocuments.length === 0 ? (
                  <div className="empty-documents">
                    <FileText size={24} />
                    <p>No indexed documents yet</p>
                    <span>Your documents will appear here.</span>
                  </div>
                ) : (
                  uploadedDocuments.map((document) => (
                    <div className="document-item" key={document.id}>
                      <div className="document-file-icon">
                        <FileText size={18} />
                      </div>
                      <div className="document-details">
                        <strong>{document.name}</strong>
                        <span>{document.chunks} chunks indexed</span>
                      </div>
                      <CheckCircle2
                        className="document-check"
                        size={17}
                      />
                    </div>
                  ))
                )}
              </div>
            </div>

            <div className="panel chat-panel">
              <div className="chat-heading">
                <div className="chat-heading-left">
                  <div className="chat-bot-icon">
                    <Bot size={21} />
                  </div>
                  <div>
                    <h3>Ask your documents</h3>
                    <p>Chat with your indexed knowledge base</p>
                  </div>
                </div>

                <button
                  className="clear-chat-button"
                  onClick={handleNewChat}
                  title="New chat"
                >
                  <Plus size={17} />
                </button>
              </div>

              <div className="chat-messages">
                {messages.map((message, index) => (
                  <div
                    className={`message-row ${
                      message.role === "user" ? "user-row" : ""
                    }`}
                    key={index}
                  >
                    <div
                      className={`message-avatar ${
                        message.role === "user" ? "user-avatar" : ""
                      }`}
                    >
                      {message.role === "user" ? (
                        <UserRound size={17} />
                      ) : (
                        <Bot size={18} />
                      )}
                    </div>

                    <div className="message-content">
                      <div className="message-author">
                        {message.role === "user" ? "You" : "RAG Assistant"}
                        {message.role === "assistant" && (
                          <span className="ai-label">AI</span>
                        )}
                      </div>

                      <div
                        className={`message-bubble ${
                          message.isError ? "message-error" : ""
                        }`}
                      >
                        {message.text}
                      </div>

                      {message.sources?.length > 0 && (
                        <div className="sources-container">
                          <div className="sources-title">
                            <Database size={14} />
                            Retrieved sources ({message.sources.length})
                          </div>

                          {message.sources.map((source, sourceIndex) => (
                            <div
                              className="source-card"
                              key={`${source.document_id || source.source}-${sourceIndex}`}
                            >
                              <div className="source-file-icon">
                                <FileText size={15} />
                              </div>

                              <div className="source-info">
                                <strong>{source.source || "Document"}</strong>
                                <span>
                                  Chunk {source.chunk_id ?? "—"}
                                </span>
                              </div>

                              <div className="similarity-info">
                                <strong>
                                  {typeof source.similarity === "number"
                                    ? `${(source.similarity * 100).toFixed(1)}%`
                                    : "—"}
                                </strong>
                                <span>Similarity</span>
                              </div>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                ))}

                {asking && (
                  <div className="message-row">
                    <div className="message-avatar">
                      <Bot size={18} />
                    </div>
                    <div className="message-content">
                      <div className="message-author">RAG Assistant</div>
                      <div className="typing-bubble">
                        <span />
                        <span />
                        <span />
                        <small>Searching your knowledge base...</small>
                      </div>
                    </div>
                  </div>
                )}

                <div ref={chatEndRef} />
              </div>

              <form className="chat-input-area" onSubmit={handleAskQuestion}>
                <div className="input-wrapper">
                  <input
                    type="text"
                    placeholder="Ask a question about your documents..."
                    value={question}
                    onChange={(event) => setQuestion(event.target.value)}
                    disabled={asking}
                  />

                  <button
                    type="submit"
                    className="send-button"
                    disabled={!question.trim() || asking}
                    aria-label="Send question"
                  >
                    <Send size={18} />
                  </button>
                </div>
                <div className="input-footer">
                  <span>
                    <Sparkles size={12} />
                    Answers grounded in your documents
                  </span>
                  <span>Powered by RAG</span>
                </div>
              </form>
            </div>
          </section>

<section className="evaluation-section" id="evaluation-section">
  <div className="evaluation-header">
    <div>
      <div className="eyebrow evaluation-eyebrow">
        <Activity size={13} />
        PERFORMANCE ANALYTICS
      </div>
      <h2>Evaluation Dashboard</h2>
      <p>Measure retrieval quality, answer faithfulness and system reliability.</p>
    </div>
    <span className="evaluation-badge">20 documents · 25 questions</span>
  </div>

  <div className="evaluation-metrics">
    <div className="evaluation-card">
      <div className="evaluation-card-top">
        <span>Retrieval Hit Rate</span>
        <Database size={19} />
      </div>
      <h3>100%</h3>
      <p>20 of 20 answerable questions</p>
      <div className="metric-track"><span style={{ width: "100%" }} /></div>
    </div>

    <div className="evaluation-card">
      <div className="evaluation-card-top">
        <span>Faithfulness</span>
        <CheckCircle2 size={19} />
      </div>
      <h3>100%</h3>
      <p>56 of 56 claims supported</p>
      <div className="metric-track"><span style={{ width: "100%" }} /></div>
      <small>19 automated evaluations + 1 manual review</small>
    </div>

    <div className="evaluation-card">
      <div className="evaluation-card-top">
        <span>Abstention Accuracy</span>
        <AlertCircle size={19} />
      </div>
      <h3>100%</h3>
      <p>5 of 5 unanswerable questions</p>
      <div className="metric-track"><span style={{ width: "100%" }} /></div>
    </div>

    <div className="evaluation-card">
      <div className="evaluation-card-top">
        <span>Unit Tests</span>
        <Activity size={19} />
      </div>
      <h3>11/11</h3>
      <p>All backend tests passed</p>
      <div className="metric-track"><span style={{ width: "100%" }} /></div>
    </div>
  </div>

  <div className="evaluation-grid">
    <div className="evaluation-panel">
      <div className="evaluation-panel-heading">
        <div>
          <h3>Retrieval Performance</h3>
          <p>Hit Rate across different top-K values</p>
        </div>
        <Database size={19} />
      </div>

      <div className="performance-table">
        <div className="performance-row table-heading">
          <span>Metric</span>
          <span>Successful Hits</span>
          <span>Hit Rate</span>
        </div>
        {[
          { k: "Hit Rate@3", hits: "20 / 20", rate: "100%" },
          { k: "Hit Rate@5", hits: "20 / 20", rate: "100%" },
          { k: "Hit Rate@10", hits: "20 / 20", rate: "100%" },
        ].map((item) => (
          <div className="performance-row" key={item.k}>
            <strong>{item.k}</strong>
            <span>{item.hits}</span>
            <span className="good-value">{item.rate}</span>
          </div>
        ))}
      </div>
    </div>

    <div className="evaluation-panel">
      <div className="evaluation-panel-heading">
        <div>
          <h3>Chunk Size Comparison</h3>
          <p>Retrieval performance with different chunk settings</p>
        </div>
        <FileText size={19} />
      </div>

      <div className="performance-table">
        <div className="performance-row table-heading">
          <span>Chunk Size</span>
          <span>Total Chunks</span>
          <span>Hit Rate</span>
        </div>
        {[
          { size: "20 words", chunks: "39", rate: "100%" },
          { size: "30 words", chunks: "21", rate: "100%" },
          { size: "50 words", chunks: "20", rate: "100%" },
        ].map((item) => (
          <div className="performance-row" key={item.size}>
            <strong>{item.size}</strong>
            <span>{item.chunks}</span>
            <span className="good-value">{item.rate}</span>
          </div>
        ))}
      </div>
      <p className="evaluation-note">
        All three configurations achieved the same hit rate on this dataset.
      </p>
    </div>
  </div>

  <div className="evaluation-panel reliability-panel">
    <div className="evaluation-panel-heading">
      <div>
        <h3>Evaluation Summary</h3>
        <p>Dataset coverage and evaluation methodology</p>
      </div>
      <Sparkles size={19} />
    </div>

    <div className="summary-grid">
      <div className="summary-item">
        <strong>20</strong>
        <span>Knowledge documents</span>
      </div>
      <div className="summary-item">
        <strong>20</strong>
        <span>Answerable questions</span>
      </div>
      <div className="summary-item">
        <strong>5</strong>
        <span>Unanswerable questions</span>
      </div>
      <div className="summary-item">
        <strong>11</strong>
        <span>Unit tests passed</span>
      </div>
    </div>

    
    

    <div className="evaluation-disclaimer">
      <AlertCircle size={17} />
      <div>
        <strong>Evaluation notes</strong>
        <p>
          Faithfulness combines 19 successful automated evaluations with
          one manually reviewed Django response. The chunk-size experiment
          uses a small synthetic document collection. These results describe
          this test dataset and do not guarantee performance on all documents.
        </p>
      </div>
    </div>

  </div>
  

  <div className="evaluation-downloads">
    <div className="evaluation-download-heading">
      <div>
        <h3>Download Evaluation Results</h3>
        <p>Export the actual evaluation results as CSV files.</p>
      </div>
    </div>

    <div className="download-grid">
      {[
        "retrieval_results.csv",
        "faithfulness_results.csv",
        "top_k_comparison.csv",
        "top_k_detailed_results.csv",
        "chunk_size_comparison.csv",
        "chunk_size_detailed_results.csv",
      ].map((filename) => (
        <a
          key={filename}
          className="download-item"
          href={`${API}/api/v1/evaluation/results/${filename}`}
          download
        >
          <span>📄 {filename}</span>
          <span>↓ Download</span>
        </a>
      ))}
    </div>
  </div>

</section>


          <footer className="page-footer">
            <span>RAG Answer Quality Lab</span>
            <span>Built for intelligent document understanding</span>
          </footer>
        </div>
      </main>
    </div>
  );
}

export default App;
