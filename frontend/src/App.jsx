import { useState, useEffect, useRef, useCallback } from "react";
import {
  getStats,
  getLeads,
  getLead,
  updateLead,
  startHunt,
  auditLead,
  auditAllLeads,
  generateOutreach,
  generateBulkOutreach,
  sendChat,
  getMapLeads,
  exportCSV,
  getCities,
} from "./api";
import {
  Search,
  MapPin,
  Phone,
  Star,
  Globe,
  Shield,
  Zap,
  MessageCircle,
  Download,
  Play,
  Eye,
  Send,
  Bot,
  X,
  ChevronDown,
  Filter,
  TrendingUp,
  Users,
  Target,
  CheckCircle,
  AlertTriangle,
  RefreshCw,
  Mail,
  Smartphone,
  BarChart3,
  Activity,
} from "lucide-react";
import { MapContainer, TileLayer, CircleMarker, Popup } from "react-leaflet";
import {
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

// ==================== Constants ====================
const NICHE_LABELS = {
  skin_doctor: "🏥 Skin Doctor",
  real_estate: "🏠 Real Estate",
  coaching: "📚 Coaching",
};
const NICHE_COLORS = {
  skin_doctor: "#ec4899",
  real_estate: "#10b981",
  coaching: "#6366f1",
};
const STATUS_COLORS = {
  no_website: "#ef4444",
  insecure: "#f59e0b",
  good: "#10b981",
};

// ==================== Health Score Circle ====================
function HealthScoreCircle({ score, size = 60 }) {
  const radius = (size - 8) / 2;
  const circumference = 2 * Math.PI * radius;
  const progress = (score / 100) * circumference;
  const color = score >= 70 ? "#10b981" : score >= 40 ? "#f59e0b" : "#ef4444";

  return (
    <div
      className="relative inline-flex items-center justify-center"
      style={{ width: size, height: size }}
    >
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="rgba(255,255,255,0.1)"
          strokeWidth="4"
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth="4"
          strokeDasharray={circumference}
          strokeDashoffset={circumference - progress}
          strokeLinecap="round"
        />
      </svg>
      <span className="absolute text-xs font-bold" style={{ color }}>
        {score}
      </span>
    </div>
  );
}

// ==================== Stat Card ====================
function StatCard({ icon: Icon, label, value, color, subtext }) {
  return (
    <div className="stat-card neon-glow group">
      <div className={`p-3 rounded-xl mb-3 ${color} bg-opacity-20`}>
        <Icon className="w-6 h-6 text-white" />
      </div>
      <p className="text-2xl font-bold text-white neon-text">{value}</p>
      <p className="text-sm text-gray-400 mt-1">{label}</p>
      {subtext && <p className="text-xs text-gray-500 mt-1">{subtext}</p>}
    </div>
  );
}

// ==================== Lead Map ====================
function LeadMap({ leads }) {
  const nicheMarkers = leads.filter((l) => l.lat && l.lng);
  if (!nicheMarkers.length) {
    return (
      <div className="glass p-8 flex items-center justify-center h-96">
        <p className="text-gray-400">
          No leads with location data. Run a hunt first!
        </p>
      </div>
    );
  }

  return (
    <MapContainer
      center={[22.5, 78.9]}
      zoom={5}
      style={{ height: "400px", width: "100%" }}
      className="rounded-xl"
      attributionControl={false}
    >
      <TileLayer url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png" />
      {nicheMarkers.map((lead) => (
        <CircleMarker
          key={lead.id}
          center={[lead.lat, lead.lng]}
          radius={8}
          pathOptions={{
            color: NICHE_COLORS[lead.niche] || "#6366f1",
            weight: 2,
            fillOpacity: 0.7,
          }}
        >
          <Popup>
            <div className="text-sm">
              <p className="font-bold">{lead.name}</p>
              <p>{NICHE_LABELS[lead.niche]}</p>
              <p>Health: {lead.health_score}/100</p>
              <p
                className={
                  lead.website_status === "no_website"
                    ? "text-red-400"
                    : "text-yellow-400"
                }
              >
                {lead.website_status === "no_website"
                  ? "❌ No Website"
                  : "⚠️ Insecure"}
              </p>
            </div>
          </Popup>
        </CircleMarker>
      ))}
    </MapContainer>
  );
}

// ==================== Lead Detail Modal ====================
function LeadDetailModal({ lead, onClose, onAudit, onOutreach, onUpdate }) {
  const [activeTab, setActiveTab] = useState("overview");
  const [outreachData, setOutreachData] = useState(null);
  const [loading, setLoading] = useState(false);

  if (!lead) return null;

  const handleAudit = async () => {
    setLoading(true);
    try {
      await onAudit(lead.id);
    } finally {
      setLoading(false);
    }
  };

  const handleOutreach = async () => {
    setLoading(true);
    try {
      const data = await onOutreach(lead.id);
      setOutreachData(data);
      setActiveTab("outreach");
    } finally {
      setLoading(false);
    }
  };

  const openWhatsApp = (phone, message) => {
    const cleanPhone = phone?.replace(/[^0-9+]/g, "") || "";
    const encodedMsg = encodeURIComponent(message || "Hello!");
    window.open(
      `https://wa.me/${cleanPhone.replace("+", "")}?text=${encodedMsg}`,
      "_blank",
    );
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm p-4"
      onClick={onClose}
    >
      <div
        className="glass w-full max-w-3xl max-h-[90vh] overflow-y-auto p-6"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex justify-between items-start mb-6">
          <div>
            <h2 className="text-2xl font-bold text-white">{lead.name}</h2>
            <p className="text-gray-400 mt-1">{lead.address}</p>
            <div className="flex gap-2 mt-2">
              <span className="px-2 py-1 rounded-full text-xs font-medium bg-primary-500/20 text-primary-300">
                {NICHE_LABELS[lead.niche]}
              </span>
              <span
                className={`px-2 py-1 rounded-full text-xs font-medium ${
                  lead.website_status === "no_website"
                    ? "bg-red-500/20 text-red-300"
                    : "bg-yellow-500/20 text-yellow-300"
                }`}
              >
                {lead.website_status === "no_website"
                  ? "No Website"
                  : "Insecure (HTTP)"}
              </span>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-2 hover:bg-white/10 rounded-lg transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Tabs */}
        <div className="flex gap-1 mb-6 bg-dark-800 rounded-lg p-1">
          {["overview", "audit", "outreach"].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-colors capitalize ${
                activeTab === tab
                  ? "bg-primary-500 text-white"
                  : "text-gray-400 hover:text-white"
              }`}
            >
              {tab}
            </button>
          ))}
        </div>

        {activeTab === "overview" && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="glass p-4 text-center">
                <Star className="w-5 h-5 mx-auto text-yellow-400 mb-1" />
                <p className="text-lg font-bold">{lead.rating || "N/A"}</p>
                <p className="text-xs text-gray-400">Rating</p>
              </div>
              <div className="glass p-4 text-center">
                <Users className="w-5 h-5 mx-auto text-blue-400 mb-1" />
                <p className="text-lg font-bold">{lead.review_count || 0}</p>
                <p className="text-xs text-gray-400">Reviews</p>
              </div>
              <div className="glass p-4 text-center">
                <HealthScoreCircle score={lead.health_score} size={50} />
                <p className="text-xs text-gray-400 mt-1">Health</p>
              </div>
              <div className="glass p-4 text-center">
                <Phone className="w-5 h-5 mx-auto text-green-400 mb-1" />
                <p className="text-sm font-bold">{lead.phone || "N/A"}</p>
                <p className="text-xs text-gray-400">Phone</p>
              </div>
            </div>

            {lead.phone && (
              <button
                onClick={() =>
                  openWhatsApp(lead.phone, lead.personalized_message)
                }
                className="w-full btn-primary flex items-center justify-center gap-2 py-3"
              >
                <MessageCircle className="w-5 h-5" />
                Send WhatsApp Message
              </button>
            )}

            <div className="flex gap-2">
              <button
                onClick={handleAudit}
                disabled={loading}
                className="flex-1 btn-secondary flex items-center justify-center gap-2"
              >
                <Shield className="w-4 h-4" />{" "}
                {loading ? "Auditing..." : "Run Audit"}
              </button>
              <button
                onClick={handleOutreach}
                disabled={loading}
                className="flex-1 btn-primary flex items-center justify-center gap-2"
              >
                <Zap className="w-4 h-4" />{" "}
                {loading ? "Generating..." : "Generate Outreach"}
              </button>
            </div>
          </div>
        )}

        {activeTab === "audit" && (
          <div className="space-y-4">
            <div className="flex items-center gap-4 mb-4">
              <HealthScoreCircle score={lead.health_score} size={80} />
              <div>
                <p className="text-xl font-bold">
                  Health Score: {lead.health_score}/100
                </p>
                <p className="text-gray-400 text-sm">
                  {lead.audit_notes || "No audit data yet"}
                </p>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              {[
                {
                  label: "Mobile Friendly",
                  value: lead.mobile_friendly,
                  icon: Smartphone,
                },
                {
                  label: "WhatsApp Button",
                  value: lead.has_whatsapp,
                  icon: MessageCircle,
                },
                {
                  label: "Booking Form",
                  value: lead.has_booking_form,
                  icon: CheckCircle,
                },
                {
                  label: "Course List",
                  value: lead.has_course_list,
                  icon: BarChart3,
                },
                {
                  label: "Online Appointments",
                  value: lead.has_online_appointments,
                  icon: Activity,
                },
                {
                  label: "Page Speed",
                  value: lead.page_speed_score > 0,
                  icon: Zap,
                },
              ].map(({ label, value, icon: Icon }) => (
                <div key={label} className="glass p-3 flex items-center gap-3">
                  <Icon className="w-4 h-4 text-gray-400" />
                  <span className="text-sm text-gray-300">{label}</span>
                  <span
                    className={`ml-auto text-sm font-medium ${value ? "text-green-400" : "text-red-400"}`}
                  >
                    {value ? "✓" : "✗"}
                  </span>
                </div>
              ))}
            </div>
            <button
              onClick={handleAudit}
              disabled={loading}
              className="w-full btn-secondary flex items-center justify-center gap-2"
            >
              <RefreshCw
                className={`w-4 h-4 ${loading ? "animate-spin" : ""}`}
              />
              {loading ? "Auditing..." : "Re-run Audit"}
            </button>
          </div>
        )}

        {activeTab === "outreach" && (
          <div className="space-y-4">
            {outreachData ? (
              <>
                <div className="glass p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <MessageCircle className="w-4 h-4 text-green-400" />
                    <h4 className="font-medium text-green-400">
                      WhatsApp Message
                    </h4>
                  </div>
                  <p className="text-sm text-gray-300 whitespace-pre-wrap">
                    {outreachData.whatsapp_message}
                  </p>
                  {lead.phone && (
                    <button
                      onClick={() =>
                        openWhatsApp(lead.phone, outreachData.whatsapp_message)
                      }
                      className="mt-3 btn-primary text-sm flex items-center gap-2"
                    >
                      <Send className="w-4 h-4" /> Send via WhatsApp
                    </button>
                  )}
                </div>
                <div className="glass p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Smartphone className="w-4 h-4 text-blue-400" />
                    <h4 className="font-medium text-blue-400">SMS Message</h4>
                  </div>
                  <p className="text-sm text-gray-300 whitespace-pre-wrap">
                    {outreachData.sms_message}
                  </p>
                </div>
                <div className="glass p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Mail className="w-4 h-4 text-purple-400" />
                    <h4 className="font-medium text-purple-400">Email</h4>
                  </div>
                  <p className="text-sm font-medium text-gray-200">
                    {outreachData.email_subject}
                  </p>
                  <p className="text-sm text-gray-300 mt-1 whitespace-pre-wrap">
                    {outreachData.email_body}
                  </p>
                </div>
                {outreachData.objection_responses &&
                  Object.keys(outreachData.objection_responses).length > 0 && (
                    <div className="glass p-4">
                      <h4 className="font-medium text-yellow-400 mb-3">
                        🎯 Objection Responses
                      </h4>
                      {Object.entries(outreachData.objection_responses).map(
                        ([key, value]) => (
                          <div key={key} className="mb-3">
                            <p className="text-xs text-gray-400 mb-1">
                              If they say: "{key}"
                            </p>
                            <p className="text-sm text-gray-300">{value}</p>
                          </div>
                        ),
                      )}
                    </div>
                  )}
              </>
            ) : (
              <div className="text-center py-8">
                <p className="text-gray-400 mb-4">No outreach generated yet</p>
                <button
                  onClick={handleOutreach}
                  disabled={loading}
                  className="btn-primary flex items-center gap-2 mx-auto"
                >
                  <Zap className="w-4 h-4" />{" "}
                  {loading ? "Generating..." : "Generate Outreach Messages"}
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

// ==================== Chat Bot ====================
function ChatBot({ leadId, leadNiche }) {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Namaste! 🙏 I'm your India LeadFlow AI assistant. How can I help you today?",
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;
    const userMsg = input.trim();
    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: userMsg }]);
    setLoading(true);

    try {
      const data = await sendChat({
        message: userMsg,
        lead_id: leadId,
        session_id: 1,
      });
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: data.response },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "Sorry, I'm having trouble connecting. Please try again.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      {/* Floating Chat Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="fixed bottom-6 right-6 z-40 w-14 h-14 rounded-full bg-gradient-to-r from-primary-500 to-neon-violet shadow-lg shadow-primary-500/30 flex items-center justify-center hover:scale-110 transition-transform"
      >
        {isOpen ? (
          <X className="w-6 h-6 text-white" />
        ) : (
          <Bot className="w-6 h-6 text-white" />
        )}
      </button>

      {/* Chat Window */}
      {isOpen && (
        <div className="fixed bottom-24 right-6 z-40 w-96 h-[500px] glass flex flex-col shadow-2xl shadow-primary-500/10">
          <div className="p-4 border-b border-white/10 bg-gradient-to-r from-primary-500/20 to-neon-violet/20">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-full bg-gradient-to-r from-primary-500 to-neon-violet flex items-center justify-center">
                <Bot className="w-5 h-5 text-white" />
              </div>
              <div>
                <h3 className="font-bold text-white">LeadFlow AI Bot</h3>
                <p className="text-xs text-gray-400">Your sales assistant</p>
              </div>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-4 space-y-3">
            {messages.map((msg, i) => (
              <div
                key={i}
                className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
              >
                <div
                  className={`max-w-[80%] p-3 rounded-xl text-sm whitespace-pre-wrap ${
                    msg.role === "user"
                      ? "bg-primary-500/30 text-white rounded-br-none"
                      : "bg-white/5 text-gray-200 rounded-bl-none"
                  }`}
                >
                  {msg.content}
                </div>
              </div>
            ))}
            {loading && (
              <div className="flex justify-start">
                <div className="bg-white/5 p-3 rounded-xl rounded-bl-none">
                  <div className="flex gap-1">
                    <span className="w-2 h-2 bg-primary-400 rounded-full animate-bounce" />
                    <span className="w-2 h-2 bg-primary-400 rounded-full animate-bounce delay-100" />
                    <span className="w-2 h-2 bg-primary-400 rounded-full animate-bounce delay-200" />
                  </div>
                </div>
              </div>
            )}
            <div ref={chatEndRef} />
          </div>

          <div className="p-3 border-t border-white/10">
            <div className="flex gap-2">
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleSend()}
                placeholder="Ask about websites, pricing..."
                className="flex-1 bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-primary-500"
              />
              <button
                onClick={handleSend}
                disabled={loading || !input.trim()}
                className="p-2 rounded-lg bg-primary-500 hover:bg-primary-600 disabled:opacity-50 transition-colors"
              >
                <Send className="w-4 h-4 text-white" />
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

// ==================== Main App ====================
export default function App() {
  const [stats, setStats] = useState(null);
  const [leads, setLeads] = useState([]);
  const [mapLeads, setMapLeads] = useState([]);
  const [totalLeads, setTotalLeads] = useState(0);
  const [page, setPage] = useState(0);
  const [filters, setFilters] = useState({
    niche: "",
    city: "",
    website_status: "",
    outreach_status: "",
  });
  const [selectedLead, setSelectedLead] = useState(null);
  const [loading, setLoading] = useState(false);
  const [huntLoading, setHuntLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [cities, setCities] = useState([]);
  const [showHuntModal, setShowHuntModal] = useState(false);
  const [huntConfig, setHuntConfig] = useState({
    cities: ["Delhi"],
    niches: ["skin_doctor"],
    max_per_combo: 10,
  });

  const loadData = useCallback(async () => {
    try {
      const [statsData, leadsData, mapData, citiesData] = await Promise.all([
        getStats(),
        getLeads({ skip: page * 50, limit: 50, ...filters }),
        getMapLeads(),
        getCities(),
      ]);
      setStats(statsData);
      setLeads(leadsData.leads);
      setTotalLeads(leadsData.total);
      setMapLeads(mapData.leads);
      setCities(citiesData.cities);
    } catch (err) {
      console.error("Failed to load data:", err);
    }
  }, [page, filters]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const showMsg = (msg) => {
    setMessage(msg);
    setTimeout(() => setMessage(""), 4000);
  };

  const handleRealHunt = async () => {
    setHuntLoading(true);
    setShowHuntModal(false);
    showMsg("Scraping Google Maps... This may take 30-60 seconds");
    try {
      const data = await startHunt(huntConfig);
      showMsg(data.message);
      loadData();
    } catch {
      showMsg("Hunt failed - check backend logs");
    } finally {
      setHuntLoading(false);
    }
  };

  const handleAuditAll = async () => {
    setLoading(true);
    try {
      const data = await auditAllLeads();
      showMsg(`🔍 ${data.message}`);
      loadData();
    } catch {
      showMsg("❌ Audit failed");
    } finally {
      setLoading(false);
    }
  };

  const handleBulkOutreach = async () => {
    setLoading(true);
    try {
      const data = await generateBulkOutreach();
      showMsg(`✉️ ${data.message}`);
      loadData();
    } catch {
      showMsg("❌ Outreach generation failed");
    } finally {
      setLoading(false);
    }
  };

  const handleAudit = async (leadId) => {
    const data = await auditLead(leadId);
    showMsg(`✅ Audit complete - Score: ${data.health_score}`);
    loadData();
    return data;
  };

  const handleOutreach = async (leadId) => {
    const data = await generateOutreach(leadId);
    showMsg("✉️ Outreach messages generated!");
    return data;
  };

  const handleStatusUpdate = async (leadId, status) => {
    await updateLead(leadId, { outreach_status: status });
    showMsg(`✅ Status updated to: ${status}`);
    loadData();
  };

  const openWhatsApp = (phone, message) => {
    const cleanPhone = phone?.replace(/[^0-9+]/g, "") || "";
    const encodedMsg = encodeURIComponent(message || "Hello!");
    window.open(
      `https://wa.me/${cleanPhone.replace("+", "")}?text=${encodedMsg}`,
      "_blank",
    );
  };

  // Chart data
  const nicheChartData = stats
    ? Object.entries(stats.niche_stats || {}).map(([k, v]) => ({
        name: NICHE_LABELS[k] || k,
        value: v,
        color: NICHE_COLORS[k] || "#6366f1",
      }))
    : [];

  const cityChartData = stats
    ? Object.entries(stats.city_stats || {})
        .slice(0, 6)
        .map(([k, v]) => ({
          name: k,
          leads: v,
        }))
    : [];

  return (
    <div className="min-h-screen bg-dark-900">
      {/* Header */}
      <header className="glass sticky top-0 z-30 border-b border-white/5">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-r from-primary-500 to-neon-violet flex items-center justify-center shadow-lg shadow-primary-500/30">
              <Zap className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold bg-gradient-to-r from-primary-400 to-neon-violet bg-clip-text text-transparent">
                India LeadFlow AI
              </h1>
              <p className="text-xs text-gray-500">Autonomous Sales Engine</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setShowHuntModal(true)}
              disabled={huntLoading}
              className="btn-primary text-sm flex items-center gap-2"
            >
              <Search className="w-4 h-4" />{" "}
              {huntLoading ? "Hunting..." : "Hunt Leads"}
            </button>
            <button
              onClick={handleAuditAll}
              disabled={loading}
              className="btn-secondary text-sm flex items-center gap-2"
            >
              <Shield className="w-4 h-4" /> Audit All
            </button>
            <button
              onClick={handleBulkOutreach}
              disabled={loading}
              className="btn-secondary text-sm flex items-center gap-2"
            >
              <Send className="w-4 h-4" /> Generate Outreach
            </button>
            <button
              onClick={() => exportCSV(filters)}
              className="btn-secondary text-sm flex items-center gap-2"
            >
              <Download className="w-4 h-4" /> CSV
            </button>
          </div>
        </div>
      </header>

      {/* Toast Message */}
      {message && (
        <div className="fixed top-20 right-4 z-50 glass px-4 py-3 neon-glow max-w-md">
          <p className="text-sm text-white">{message}</p>
        </div>
      )}

      <main className="max-w-7xl mx-auto px-4 py-6 space-y-6">
        {/* Stats Row */}
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
          <StatCard
            icon={Users}
            label="Total Leads"
            value={stats?.total_leads || 0}
            color="bg-primary-500"
          />
          <StatCard
            icon={Target}
            label="Contacted"
            value={stats?.contacted || 0}
            color="bg-blue-500"
          />
          <StatCard
            icon={TrendingUp}
            label="Replied"
            value={stats?.replied || 0}
            color="bg-green-500"
          />
          <StatCard
            icon={CheckCircle}
            label="Converted"
            value={stats?.converted || 0}
            color="bg-emerald-500"
          />
          <StatCard
            icon={AlertTriangle}
            label="No Website"
            value={stats?.no_website || 0}
            color="bg-red-500"
          />
          <StatCard
            icon={Shield}
            label="Insecure"
            value={stats?.insecure || 0}
            color="bg-yellow-500"
          />
        </div>

        {/* Charts + Map Row */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Niche Pie Chart */}
          <div className="glass p-4">
            <h3 className="text-sm font-medium text-gray-400 mb-4">
              Leads by Niche
            </h3>
            {nicheChartData.length > 0 ? (
              <ResponsiveContainer width="100%" height={200}>
                <PieChart>
                  <Pie
                    data={nicheChartData}
                    cx="50%"
                    cy="50%"
                    innerRadius={50}
                    outerRadius={80}
                    paddingAngle={5}
                    dataKey="value"
                  >
                    {nicheChartData.map((entry, i) => (
                      <Cell key={i} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      background: "#1a1a3e",
                      border: "1px solid rgba(255,255,255,0.1)",
                      borderRadius: "8px",
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-[200px] flex items-center justify-center text-gray-500">
                No data
              </div>
            )}
            <div className="flex justify-center gap-4 mt-2">
              {nicheChartData.map((d) => (
                <div
                  key={d.name}
                  className="flex items-center gap-1 text-xs text-gray-400"
                >
                  <span
                    className="w-2 h-2 rounded-full"
                    style={{ background: d.color }}
                  />
                  {d.name}
                </div>
              ))}
            </div>
          </div>

          {/* City Bar Chart */}
          <div className="glass p-4">
            <h3 className="text-sm font-medium text-gray-400 mb-4">
              Leads by City
            </h3>
            {cityChartData.length > 0 ? (
              <ResponsiveContainer width="100%" height={240}>
                <BarChart data={cityChartData}>
                  <XAxis
                    dataKey="name"
                    tick={{ fill: "#9ca3af", fontSize: 11 }}
                  />
                  <YAxis tick={{ fill: "#9ca3af", fontSize: 11 }} />
                  <Tooltip
                    contentStyle={{
                      background: "#1a1a3e",
                      border: "1px solid rgba(255,255,255,0.1)",
                      borderRadius: "8px",
                    }}
                  />
                  <Bar dataKey="leads" fill="#6366f1" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-[240px] flex items-center justify-center text-gray-500">
                No data
              </div>
            )}
          </div>

          {/* Map */}
          <div className="glass p-4">
            <h3 className="text-sm font-medium text-gray-400 mb-4">
              Lead Locations
            </h3>
            <LeadMap leads={mapLeads} />
          </div>
        </div>

        {/* Filters */}
        <div className="glass p-4">
          <div className="flex flex-wrap gap-3 items-center">
            <Filter className="w-4 h-4 text-gray-400" />
            <select
              value={filters.niche}
              onChange={(e) => {
                setFilters({ ...filters, niche: e.target.value });
                setPage(0);
              }}
              className="bg-dark-700 border border-white/10 rounded-lg px-3 py-2 text-sm text-gray-300 focus:outline-none focus:border-primary-500"
            >
              <option value="">All Niches</option>
              <option value="skin_doctor">🏥 Skin Doctor</option>
              <option value="real_estate">🏠 Real Estate</option>
              <option value="coaching">📚 Coaching</option>
            </select>
            <select
              value={filters.city}
              onChange={(e) => {
                setFilters({ ...filters, city: e.target.value });
                setPage(0);
              }}
              className="bg-dark-700 border border-white/10 rounded-lg px-3 py-2 text-sm text-gray-300 focus:outline-none focus:border-primary-500"
            >
              <option value="">All Cities</option>
              {cities.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
            <select
              value={filters.website_status}
              onChange={(e) => {
                setFilters({ ...filters, website_status: e.target.value });
                setPage(0);
              }}
              className="bg-dark-700 border border-white/10 rounded-lg px-3 py-2 text-sm text-gray-300 focus:outline-none focus:border-primary-500"
            >
              <option value="">All Status</option>
              <option value="no_website">No Website</option>
              <option value="insecure">Insecure (HTTP)</option>
            </select>
            <select
              value={filters.outreach_status}
              onChange={(e) => {
                setFilters({ ...filters, outreach_status: e.target.value });
                setPage(0);
              }}
              className="bg-dark-700 border border-white/10 rounded-lg px-3 py-2 text-sm text-gray-300 focus:outline-none focus:border-primary-500"
            >
              <option value="">All Outreach</option>
              <option value="new">New</option>
              <option value="contacted">Contacted</option>
              <option value="replied">Replied</option>
              <option value="converted">Converted</option>
            </select>
            <span className="text-sm text-gray-500 ml-auto">
              {totalLeads} leads found
            </span>
          </div>
        </div>

        {/* Leads Table */}
        <div className="glass overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-white/5">
                  <th className="text-left px-4 py-3 text-xs font-medium text-gray-400 uppercase">
                    Business
                  </th>
                  <th className="text-left px-4 py-3 text-xs font-medium text-gray-400 uppercase">
                    Niche
                  </th>
                  <th className="text-left px-4 py-3 text-xs font-medium text-gray-400 uppercase">
                    City
                  </th>
                  <th className="text-center px-4 py-3 text-xs font-medium text-gray-400 uppercase">
                    Rating
                  </th>
                  <th className="text-center px-4 py-3 text-xs font-medium text-gray-400 uppercase">
                    Health
                  </th>
                  <th className="text-center px-4 py-3 text-xs font-medium text-gray-400 uppercase">
                    Status
                  </th>
                  <th className="text-center px-4 py-3 text-xs font-medium text-gray-400 uppercase">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody>
                {leads.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="text-center py-12 text-gray-500">
                      <p className="text-lg mb-2">No leads yet</p>
                      <p className="text-sm">
                        Click "Hunt Leads" to scrape real businesses from Google Maps
                      </p>
                    </td>
                  </tr>
                ) : (
                  leads.map((lead) => (
                    <tr
                      key={lead.id}
                      className="border-b border-white/5 hover:bg-white/5 transition-colors cursor-pointer"
                      onClick={() => setSelectedLead(lead)}
                    >
                      <td className="px-4 py-3">
                        <div>
                          <p className="font-medium text-white text-sm">
                            {lead.name}
                          </p>
                          <p className="text-xs text-gray-500">
                            {lead.phone || "No phone"}
                          </p>
                        </div>
                      </td>
                      <td className="px-4 py-3">
                        <span
                          className="text-xs px-2 py-1 rounded-full"
                          style={{
                            background: `${NICHE_COLORS[lead.niche]}20`,
                            color: NICHE_COLORS[lead.niche],
                          }}
                        >
                          {NICHE_LABELS[lead.niche] || lead.niche}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-300">
                        {lead.city}
                      </td>
                      <td className="px-4 py-3 text-center">
                        <span className="text-sm text-yellow-400">
                          ⭐ {lead.rating || "N/A"}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-center">
                        <HealthScoreCircle
                          score={lead.health_score}
                          size={40}
                        />
                      </td>
                      <td className="px-4 py-3 text-center">
                        <span
                          className={`text-xs px-2 py-1 rounded-full ${
                            lead.website_status === "no_website"
                              ? "bg-red-500/20 text-red-300"
                              : "bg-yellow-500/20 text-yellow-300"
                          }`}
                        >
                          {lead.website_status === "no_website"
                            ? "No Site"
                            : "HTTP"}
                        </span>
                      </td>
                      <td className="px-4 py-3">
                        <div
                          className="flex items-center justify-center gap-1"
                          onClick={(e) => e.stopPropagation()}
                        >
                          {lead.phone && (
                            <button
                              onClick={() =>
                                openWhatsApp(
                                  lead.phone,
                                  lead.personalized_message,
                                )
                              }
                              className="p-1.5 rounded-lg bg-green-500/20 text-green-400 hover:bg-green-500/30 transition-colors"
                              title="Send WhatsApp"
                            >
                              <MessageCircle className="w-4 h-4" />
                            </button>
                          )}
                          <button
                            onClick={() => setSelectedLead(lead)}
                            className="p-1.5 rounded-lg bg-primary-500/20 text-primary-400 hover:bg-primary-500/30 transition-colors"
                            title="View Details"
                          >
                            <Eye className="w-4 h-4" />
                          </button>
                          {lead.outreach_status === "new" && (
                            <button
                              onClick={() =>
                                handleStatusUpdate(lead.id, "contacted")
                              }
                              className="p-1.5 rounded-lg bg-blue-500/20 text-blue-400 hover:bg-blue-500/30 transition-colors"
                              title="Mark Contacted"
                            >
                              <CheckCircle className="w-4 h-4" />
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          {totalLeads > 50 && (
            <div className="flex items-center justify-between px-4 py-3 border-t border-white/5">
              <button
                onClick={() => setPage(Math.max(0, page - 1))}
                disabled={page === 0}
                className="btn-secondary text-sm disabled:opacity-30"
              >
                ← Previous
              </button>
              <span className="text-sm text-gray-400">
                Page {page + 1} of {Math.ceil(totalLeads / 50)}
              </span>
              <button
                onClick={() => setPage(page + 1)}
                disabled={(page + 1) * 50 >= totalLeads}
                className="btn-secondary text-sm disabled:opacity-30"
              >
                Next →
              </button>
            </div>
          )}
        </div>
      </main>

      {/* Lead Detail Modal */}
      {selectedLead && (
        <LeadDetailModal
          lead={selectedLead}
          onClose={() => {
            setSelectedLead(null);
            loadData();
          }}
          onAudit={handleAudit}
          onOutreach={handleOutreach}
          onUpdate={handleStatusUpdate}
        />
      )}

      {/* Chat Bot */}
      <ChatBot leadId={selectedLead?.id} leadNiche={selectedLead?.niche} />

      {/* Hunt Modal */}
      {showHuntModal && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm p-4"
          onClick={() => setShowHuntModal(false)}
        >
          <div
            className="glass w-full max-w-md p-6"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-xl font-bold text-white">Hunt Real Leads</h2>
              <button
                onClick={() => setShowHuntModal(false)}
                className="p-2 hover:bg-white/10 rounded-lg transition-colors"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-2">City</label>
                <select
                  value={huntConfig.cities[0]}
                  onChange={(e) =>
                    setHuntConfig({ ...huntConfig, cities: [e.target.value] })
                  }
                  className="w-full bg-dark-700 border border-white/10 rounded-lg px-3 py-2.5 text-sm text-gray-300 focus:outline-none focus:border-primary-500"
                >
                  <option value="Delhi">Delhi</option>
                  <option value="Mumbai">Mumbai</option>
                  <option value="Bangalore">Bangalore</option>
                  <option value="Hyderabad">Hyderabad</option>
                  <option value="Chennai">Chennai</option>
                  <option value="Kolkata">Kolkata</option>
                  <option value="Pune">Pune</option>
                  <option value="Ahmedabad">Ahmedabad</option>
                  <option value="Jaipur">Jaipur</option>
                  <option value="Lucknow">Lucknow</option>
                  <option value="Chandigarh">Chandigarh</option>
                  <option value="Indore">Indore</option>
                  <option value="Bhopal">Bhopal</option>
                  <option value="Kochi">Kochi</option>
                  <option value="Nagpur">Nagpur</option>
                </select>
              </div>

              <div>
                <label className="block text-sm text-gray-400 mb-2">Niche</label>
                <select
                  value={huntConfig.niches[0]}
                  onChange={(e) =>
                    setHuntConfig({ ...huntConfig, niches: [e.target.value] })
                  }
                  className="w-full bg-dark-700 border border-white/10 rounded-lg px-3 py-2.5 text-sm text-gray-300 focus:outline-none focus:border-primary-500"
                >
                  <option value="skin_doctor">Skin Doctor / Clinic</option>
                  <option value="real_estate">Real Estate Agent</option>
                  <option value="coaching">Coaching Center</option>
                </select>
              </div>

              <div>
                <label className="block text-sm text-gray-400 mb-2">
                  Max Leads Per Search
                </label>
                <select
                  value={huntConfig.max_per_combo}
                  onChange={(e) =>
                    setHuntConfig({
                      ...huntConfig,
                      max_per_combo: parseInt(e.target.value),
                    })
                  }
                  className="w-full bg-dark-700 border border-white/10 rounded-lg px-3 py-2.5 text-sm text-gray-300 focus:outline-none focus:border-primary-500"
                >
                  <option value="5">5 leads</option>
                  <option value="10">10 leads</option>
                  <option value="20">20 leads</option>
                  <option value="30">30 leads</option>
                  <option value="50">50 leads</option>
                </select>
              </div>

              <div className="glass p-3 text-xs text-gray-400">
                <p>This will scrape Google Maps for real businesses in the selected city and niche that have no website or insecure (HTTP) websites.</p>
                <p className="mt-1 text-yellow-400">Note: Scraping may take 30-60 seconds.</p>
              </div>

              <button
                onClick={handleRealHunt}
                disabled={huntLoading}
                className="w-full btn-primary flex items-center justify-center gap-2 py-3 text-base"
              >
                <Search className="w-5 h-5" />
                {huntLoading ? "Scraping Google Maps..." : "Start Hunting"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
