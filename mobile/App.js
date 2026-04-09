import { useState, useEffect } from "react";
import {
  View,
  TextInput,
  Text,
  ScrollView,
  TouchableOpacity,
  ActivityIndicator,
  StyleSheet,
  Alert,
  KeyboardAvoidingView,
  Platform,
} from "react-native";
import AsyncStorage from "@react-native-async-storage/async-storage";

const API_URL = "http://TU_IP:8000";   // ← cambia por tu IP real

// ─────────────────────────────────────────
//  Pantalla de Login / Registro
// ─────────────────────────────────────────
function AuthScreen({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [email,    setEmail]    = useState("");
  const [isRegister, setIsRegister] = useState(false);
  const [loading,    setLoading]    = useState(false);

  const submit = async () => {
    if (!username || !password) {
      Alert.alert("Error", "Usuario y contraseña son obligatorios");
      return;
    }
    setLoading(true);
    try {
      const endpoint = isRegister ? "/auth/register" : "/auth/login";
      const body = isRegister
        ? { username, password, email }
        : { username, password };

      const res = await fetch(`${API_URL}${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });

      const data = await res.json();

      if (!res.ok) {
        Alert.alert("Error", data.detail || "Ocurrió un error");
        return;
      }

      if (isRegister) {
        Alert.alert("Cuenta creada", "Ahora puedes iniciar sesión");
        setIsRegister(false);
        return;
      }

      await AsyncStorage.setItem("token", data.token);
      onLogin(data.token);
    } catch (e) {
      Alert.alert("Error de red", "No se pudo conectar al servidor");
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={s.center}>
      <Text style={s.title}>{isRegister ? "Crear cuenta" : "Iniciar sesión"}</Text>

      <TextInput
        style={s.input}
        placeholder="Usuario"
        placeholderTextColor="#888"
        value={username}
        onChangeText={setUsername}
        autoCapitalize="none"
      />

      {isRegister && (
        <TextInput
          style={s.input}
          placeholder="Email"
          placeholderTextColor="#888"
          value={email}
          onChangeText={setEmail}
          autoCapitalize="none"
          keyboardType="email-address"
        />
      )}

      <TextInput
        style={s.input}
        placeholder="Contraseña"
        placeholderTextColor="#888"
        value={password}
        onChangeText={setPassword}
        secureTextEntry
      />

      <TouchableOpacity style={s.btn} onPress={submit} disabled={loading}>
        {loading
          ? <ActivityIndicator color="#fff" />
          : <Text style={s.btnText}>{isRegister ? "Registrar" : "Entrar"}</Text>
        }
      </TouchableOpacity>

      <TouchableOpacity onPress={() => setIsRegister(!isRegister)}>
        <Text style={s.link}>
          {isRegister ? "¿Ya tienes cuenta? Inicia sesión" : "¿No tienes cuenta? Regístrate"}
        </Text>
      </TouchableOpacity>
    </View>
  );
}

// ─────────────────────────────────────────
//  Pantalla de Chat con archivos e imágenes
// ─────────────────────────────────────────
function ChatScreen({ token, onLogout }) {
  const [msg,     setMsg]     = useState("");
  const [chat,    setChat]    = useState([]);
  const [loading, setLoading] = useState(false);
  const [showImagePrompt, setShowImagePrompt] = useState(false);
  const [imagePrompt, setImagePrompt] = useState("");

  const send = async () => {
    const text = msg.trim();
    if (!text || loading) return;

    setMsg("");
    setChat(prev => [...prev, { role: "user", text }]);
    setLoading(true);

    try {
      const res = await fetch(`${API_URL}/chat/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`,
        },
        body: JSON.stringify({ message: text }),
      });

      if (res.status === 401) {
        Alert.alert("Sesión expirada", "Por favor inicia sesión de nuevo");
        onLogout();
        return;
      }

      const data = await res.json();

      if (!res.ok) {
        setChat(prev => [...prev, { role: "ai", text: `Error: ${data.detail}`, isError: true }]);
        return;
      }

      setChat(prev => [...prev, { 
        role: "ai", 
        text: data.response,
        action: data.execution?.action,
        code: data.execution?.output,
      }]);
    } catch (e) {
      setChat(prev => [...prev, { role: "ai", text: "Sin conexión con el servidor", isError: true }]);
    } finally {
      setLoading(false);
    }
  };

  const generateImage = async () => {
    if (!imagePrompt.trim()) {
      Alert.alert("Error", "El prompt no puede estar vacío");
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/images/generate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`,
        },
        body: JSON.stringify({ prompt: imagePrompt }),
      });

      if (res.status === 401) {
        Alert.alert("Sesión expirada");
        onLogout();
        return;
      }

      const data = await res.json();

      if (!res.ok) {
        Alert.alert("Error", data.detail || "No se pudo generar la imagen");
        return;
      }

      setChat(prev => [...prev, { 
        role: "ai", 
        text: `Imagen generada: ${data.prompt}`,
        type: "image",
        imagePath: data.path,
      }]);

      setImagePrompt("");
      setShowImagePrompt(false);
    } catch (e) {
      Alert.alert("Error", "No se pudo generar la imagen");
    } finally {
      setLoading(false);
    }
  };

  return (
    <KeyboardAvoidingView
      style={s.flex}
      behavior={Platform.OS === "ios" ? "padding" : "height"}
    >
      <View style={s.header}>
        <Text style={s.headerText}>Neuro AI 2.0</Text>
        <View style={s.headerButtons}>
          <TouchableOpacity onPress={async () => {
            try {
              const res = await fetch(`${API_URL}/chat/history`, {
                method: "DELETE",
                headers: {
                  "Authorization": `Bearer ${token}`,
                },
              });
              if (!res.ok) throw new Error("No se pudo borrar historial");
              setChat([]);
              Alert.alert("Éxito", "Historial borrado");
            } catch (e) {
              Alert.alert("Error", "No se pudo borrar historial");
            }
          }}>
            <Text style={s.link}>Borrar</Text>
          </TouchableOpacity>

          <TouchableOpacity onPress={onLogout}>
            <Text style={s.link}>Salir</Text>
          </TouchableOpacity>
        </View>
      </View>

      <ScrollView style={s.flex} contentContainerStyle={s.chatContainer}>
        {chat.map((c, i) => (
          <View key={i}>
            <View
              style={[
                s.bubble,
                c.role === "user" ? s.bubbleUser : s.bubbleAI,
                c.isError && s.bubbleError,
              ]}
            >
              <Text style={c.role === "user" ? s.textUser : s.textAI}>
                {c.text}
              </Text>
              {c.code && (
                <View style={s.codeBlock}>
                  <Text style={s.codeText}>{c.code.substring(0, 200)}...</Text>
                </View>
              )}
            </View>
          </View>
        ))}
        {loading && (
          <View style={s.bubbleAI}>
            <ActivityIndicator color="#00bfa5" size="small" />
          </View>
        )}
      </ScrollView>

      {showImagePrompt && (
        <View style={s.imagePromptContainer}>
          <TextInput
            style={s.inputChat}
            value={imagePrompt}
            onChangeText={setImagePrompt}
            placeholder="Describe la imagen a generar..."
            placeholderTextColor="#888"
          />
          <TouchableOpacity 
            style={[s.sendBtn, { backgroundColor: "#ff6b6b" }]} 
            onPress={generateImage}
            disabled={loading}
          >
            <Text style={s.btnText}>🎨</Text>
          </TouchableOpacity>
        </View>
      )}

      <View style={s.inputRow}>
        <TextInput
          style={s.inputChat}
          value={msg}
          onChangeText={setMsg}
          placeholder="Escribe un mensaje..."
          placeholderTextColor="#888"
          onSubmitEditing={send}
          returnKeyType="send"
        />
        <TouchableOpacity 
          style={[s.sendBtn, { marginLeft: 4 }]} 
          onPress={() => setShowImagePrompt(!showImagePrompt)}
          disabled={loading}
        >
          <Text style={s.btnText}>🎨</Text>
        </TouchableOpacity>
        <TouchableOpacity style={s.sendBtn} onPress={send} disabled={loading}>
          <Text style={s.btnText}>➤</Text>
        </TouchableOpacity>
      </View>
    </KeyboardAvoidingView>
  );
}

// ─────────────────────────────────────────
//  App raíz
// ─────────────────────────────────────────
export default function App() {
  const [token, setToken] = useState(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    AsyncStorage.getItem("token").then(t => {
      setToken(t);
      setReady(true);
    });
  }, []);

  const logout = async () => {
    await AsyncStorage.removeItem("token");
    setToken(null);
  };

  if (!ready) return <View style={s.center}><ActivityIndicator color="#00bfa5" /></View>;

  return token
    ? <ChatScreen token={token} onLogout={logout} />
    : <AuthScreen onLogin={setToken} />;
}

// ─────────────────────────────────────────
//  Estilos
// ─────────────────────────────────────────
const s = StyleSheet.create({
  flex:           { flex: 1, backgroundColor: "#0a0a0a" },
  center:         { flex: 1, backgroundColor: "#0a0a0a", justifyContent: "center", padding: 24 },
  title:          { color: "#fff", fontSize: 22, fontWeight: "600", marginBottom: 24, textAlign: "center" },
  input:          { backgroundColor: "#1a1a1a", color: "#fff", borderRadius: 8, padding: 12, marginBottom: 12, borderWidth: 1, borderColor: "#333" },
  btn:            { backgroundColor: "#00bfa5", borderRadius: 8, padding: 14, alignItems: "center", marginTop: 4 },
  btnText:        { color: "#fff", fontWeight: "600", fontSize: 15 },
  link:           { color: "#00bfa5", textAlign: "center", marginTop: 16 },
  header:         { flexDirection: "row", justifyContent: "space-between", alignItems: "center", padding: 16, borderBottomWidth: 1, borderColor: "#222" },
  headerText:     { color: "#fff", fontSize: 18, fontWeight: "600" },
  headerButtons:  { flexDirection: "row", gap: 10, alignItems: "center" },
  chatContainer:  { padding: 16, gap: 8 },
  bubble:         { maxWidth: "80%", borderRadius: 12, padding: 10, marginBottom: 4 },
  bubbleUser:     { backgroundColor: "#00bfa5", alignSelf: "flex-end" },
  bubbleAI:       { backgroundColor: "#1a1a1a", alignSelf: "flex-start" },
  bubbleError:    { backgroundColor: "#3a1a1a" },
  textUser:       { color: "#fff" },
  textAI:         { color: "#ddd" },
  codeBlock:      { backgroundColor: "#0a0a0a", borderRadius: 6, padding: 8, marginTop: 8 },
  codeText:       { color: "#00ff00", fontSize: 11, fontFamily: "monospace" },
  inputRow:       { flexDirection: "row", padding: 12, gap: 8, borderTopWidth: 1, borderColor: "#222" },
  inputChat:      { flex: 1, backgroundColor: "#1a1a1a", color: "#fff", borderRadius: 8, paddingHorizontal: 12, borderWidth: 1, borderColor: "#333" },
  sendBtn:        { backgroundColor: "#00bfa5", borderRadius: 8, width: 44, alignItems: "center", justifyContent: "center" },
  imagePromptContainer: { flexDirection: "row", padding: 12, gap: 8, backgroundColor: "#0a1a1a", borderTopWidth: 1, borderColor: "#333" },
});
