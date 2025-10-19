import { useState, useEffect, useCallback } from 'react'
import debounce from 'lodash.debounce'
import { Button } from '@/components/ui/button.jsx'
import { Input } from '@/components/ui/input.jsx'
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Alert, AlertDescription } from '@/components/ui/alert.jsx'
import { Textarea } from '@/components/ui/textarea.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs.jsx'
import { Search, Send, LogOut, User, Bot, MessageCircle, Database, AlertCircle, CheckCircle, Upload, BarChart } from 'lucide-react'
import { toast, Toaster } from 'sonner'
import './App.css'

function App() {
  // Estados de autenticação
  const [isLoggedIn, setIsLoggedIn] = useState(false)
  const [username, setUsername] = useState("")
  const [password, setPassword] = useState("")
  const [currentUser, setCurrentUser] = useState("")
  
  // Estados de busca
  const [searchQuery, setSearchQuery] = useState("")
  const [searchResults, setSearchResults] = useState([])
  
  // Estados de chat
  const [chatMessages, setChatMessages] = useState([])
  const [chatInput, setChatInput] = useState("")
  
  // Estados de loading
  const [isSearching, setIsSearching] = useState(false)
  const [isChatting, setIsChatting] = useState(false)
  const [isLoggingIn, setIsLoggingIn] = useState(false)
  const [isRegistering, setIsRegistering] = useState(false)
  
  // Estados de estatísticas
  const [stats, setStats] = useState(null)
  
  // Estados de UI
  const [showRegister, setShowRegister] = useState(false)

  const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:5000"

  // Verificar se já está logado ao carregar a página
  useEffect(() => {
    checkAuthStatus()
  }, [])

  const checkAuthStatus = async () => {
    try {
      const response = await fetch(`${API_BASE}/api/stats`, {
        credentials: 'include'
      })
      if (response.ok) {
        setIsLoggedIn(true)
        const savedUsername = localStorage.getItem('mu_username')
        if (savedUsername) {
          setCurrentUser(savedUsername)
          setChatMessages([{ 
            type: "system", 
            content: `Bem-vindo de volta, ${savedUsername}! 🤖 Sou a MU com IA real. Como posso ajudá-lo hoje?`,
            timestamp: new Date().toISOString()
          }])
        }
      }
    } catch (error) {
      // Usuário não está logado, isso é normal
      console.debug("Usuário não autenticado")
    }
  }

  const handleLogin = async () => {
    // Validação no frontend
    if (!username.trim() || !password) {
      toast.error("Usuário e senha são obrigatórios")
      return
    }

    if (username.length < 3 || username.length > 30) {
      toast.error("Nome de usuário deve ter entre 3 e 30 caracteres")
      return
    }

    setIsLoggingIn(true)
    try {
      const response = await fetch(`${API_BASE}/api/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        credentials: 'include',
        body: JSON.stringify({ username, password }),
      })

      const data = await response.json()

      if (response.ok) {
        setIsLoggedIn(true)
        setCurrentUser(username)
        localStorage.setItem('mu_username', username)
        setChatMessages([{ 
          type: "system", 
          content: `Bem-vindo, ${username}! 🤖 Como posso ajudá-lo hoje?`,
          timestamp: new Date().toISOString()
        }])
        toast.success("Login realizado com sucesso!")
        setPassword("") // Limpar senha
      } else {
        toast.error(data.message || "Erro ao fazer login")
      }
    } catch (error) {
      console.error("Erro ao conectar:", error)
      toast.error("Erro ao conectar com o servidor. Verifique se o backend está rodando.")
    } finally {
      setIsLoggingIn(false)
    }
  }

  const handleRegister = async () => {
    // Validação no frontend
    if (!username.trim() || !password) {
      toast.error("Usuário e senha são obrigatórios")
      return
    }

    if (username.length < 3 || username.length > 30) {
      toast.error("Nome de usuário deve ter entre 3 e 30 caracteres")
      return
    }

    if (!/^[a-zA-Z0-9_]+$/.test(username)) {
      toast.error("Use apenas letras, números e underscores no nome de usuário")
      return
    }

    if (password.length < 6) {
      toast.error("Senha deve ter pelo menos 6 caracteres")
      return
    }

    setIsRegistering(true)
    try {
      const response = await fetch(`${API_BASE}/api/register`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        credentials: 'include',
        body: JSON.stringify({ username, password }),
      })

      const data = await response.json()

      if (response.ok) {
        toast.success("Usuário registrado com sucesso! Faça login para continuar.")
        setShowRegister(false)
        setPassword("") // Limpar senha
      } else {
        toast.error(data.message || "Erro ao registrar")
      }
    } catch (error) {
      console.error("Erro ao conectar:", error)
      toast.error("Erro ao conectar com o servidor")
    } finally {
      setIsRegistering(false)
    }
  }

  const handleLogout = async () => {
    try {
      await fetch(`${API_BASE}/api/logout`, {
        method: "POST",
        credentials: 'include'
      })
      toast.success("Logout realizado com sucesso")
    } catch (error) {
      console.error("Erro ao fazer logout:", error)
      toast.warning("Erro ao fazer logout no servidor, mas sessão local foi limpa")
    }
    
    // Limpar estado local
    setIsLoggedIn(false)
    setUsername("")
    setPassword("")
    setCurrentUser("")
    localStorage.removeItem('mu_username')
    setSearchQuery("")
    setSearchResults([])
    setChatMessages([])
    setChatInput("")
    setStats(null)
  }

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      toast.warning("Digite algo para buscar")
      return
    }

    setIsSearching(true)
    try {
      const response = await fetch(
        `${API_BASE}/api/search?query=${encodeURIComponent(searchQuery)}`, 
        {
          credentials: 'include'
        }
      )
      const data = await response.json()

      if (response.ok) {
        setSearchResults(data.results || [])
        setChatMessages(prev => [...prev, 
          { type: "user", content: `🔍 Busca: ${searchQuery}`, timestamp: new Date().toISOString() }, 
          { type: "system", content: `Encontrados ${data.count || 0} resultados.`, timestamp: new Date().toISOString() }
        ])
        toast.success(`${data.count || 0} resultados encontrados`)
      } else {
        toast.error(data.message || "Erro ao buscar")
      }
    } catch (error) {
      console.error("Erro ao buscar:", error)
      toast.error("Erro ao buscar no banco de dados")
    } finally {
      setIsSearching(false)
    }
  }

  // Debounce para busca automática
  const debouncedSearch = useCallback(
    debounce(() => {
      if (searchQuery.trim()) {
        handleSearch()
      }
    }, 800),
    [searchQuery]
  )

  const handleSendMessage = async () => {
    if (!chatInput.trim()) {
      toast.warning("Digite uma mensagem")
      return
    }

    const userMessage = chatInput
    setChatMessages(prev => [...prev, { 
      type: "user", 
      content: userMessage,
      timestamp: new Date().toISOString()
    }])
    setChatInput("")
    setIsChatting(true)

    try {
      const response = await fetch(`${API_BASE}/api/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        credentials: 'include',
        body: JSON.stringify({ message: userMessage }),
      })

      const data = await response.json()

      if (response.ok) {
        setChatMessages(prev => [...prev, { 
          type: "ai", 
          content: data.response,
          timestamp: data.timestamp
        }])
      } else {
        setChatMessages(prev => [...prev, { 
          type: "error", 
          content: `❌ Erro: ${data.message}`,
          timestamp: new Date().toISOString()
        }])
        toast.error(data.message || "Erro ao processar mensagem")
      }
    } catch (error) {
      console.error("Erro ao enviar mensagem:", error)
      setChatMessages(prev => [...prev, { 
        type: "error", 
        content: "❌ Erro ao conectar com o servidor de IA",
        timestamp: new Date().toISOString()
      }])
      toast.error("Erro ao conectar com o servidor")
    } finally {
      setIsChatting(false)
    }
  }

  const loadStats = async () => {
    try {
      const response = await fetch(`${API_BASE}/api/stats`, {
        credentials: 'include'
      })
      if (response.ok) {
        const data = await response.json()
        setStats(data)
      }
    } catch (error) {
      console.error("Erro ao carregar estatísticas:", error)
    }
  }

  // Tela de login/registro
  if (!isLoggedIn) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100 dark:from-gray-900 dark:to-gray-800">
        <Toaster position="top-right" />
        <Card className="w-full max-w-md shadow-2xl">
          <CardHeader className="space-y-1">
            <CardTitle className="text-3xl font-bold text-center bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
              MU
            </CardTitle>
            <CardDescription className="text-center">
              IA Personalizada para Programação e Tecnologia
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {!showRegister ? (
              <>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Usuário</label>
                  <Input
                    type="text"
                    placeholder="Digite seu usuário"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && handleLogin()}
                    disabled={isLoggingIn}
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Senha</label>
                  <Input
                    type="password"
                    placeholder="Digite sua senha"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && handleLogin()}
                    disabled={isLoggingIn}
                  />
                </div>
                <Alert>
                  <AlertCircle className="h-4 w-4" />
                  <AlertDescription>
                    <strong>Credenciais padrão:</strong> admin / admin123
                  </AlertDescription>
                </Alert>
              </>
            ) : (
              <>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Novo Usuário</label>
                  <Input
                    type="text"
                    placeholder="Escolha um nome de usuário"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    disabled={isRegistering}
                  />
                  <p className="text-xs text-gray-500">3-30 caracteres, apenas letras, números e _</p>
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Nova Senha</label>
                  <Input
                    type="password"
                    placeholder="Escolha uma senha segura"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    disabled={isRegistering}
                  />
                  <p className="text-xs text-gray-500">Mínimo 6 caracteres</p>
                </div>
              </>
            )}
          </CardContent>
          <CardFooter className="flex flex-col space-y-2">
            {!showRegister ? (
              <>
                <Button 
                  className="w-full" 
                  onClick={handleLogin}
                  disabled={isLoggingIn}
                >
                  {isLoggingIn ? "Entrando..." : "Entrar"}
                </Button>
                <Button 
                  variant="outline" 
                  className="w-full" 
                  onClick={() => setShowRegister(true)}
                >
                  Criar Nova Conta
                </Button>
              </>
            ) : (
              <>
                <Button 
                  className="w-full" 
                  onClick={handleRegister}
                  disabled={isRegistering}
                >
                  {isRegistering ? "Registrando..." : "Registrar"}
                </Button>
                <Button 
                  variant="outline" 
                  className="w-full" 
                  onClick={() => setShowRegister(false)}
                >
                  Voltar para Login
                </Button>
              </>
            )}
          </CardFooter>
        </Card>
      </div>
    )
  }

  // Interface principal após login
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 dark:from-gray-900 dark:to-gray-800">
      <Toaster position="top-right" />
      
      {/* Header */}
      <header className="bg-white dark:bg-gray-800 shadow-md sticky top-0 z-10">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center space-x-3">
            <Bot className="h-8 w-8 text-blue-600" />
            <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
              MU AI Assistant
            </h1>
          </div>
          <div className="flex items-center space-x-4">
            <Badge variant="outline" className="flex items-center space-x-2">
              <User className="h-4 w-4" />
              <span>{currentUser}</span>
            </Badge>
            <Button variant="outline" size="sm" onClick={handleLogout}>
              <LogOut className="h-4 w-4 mr-2" />
              Sair
            </Button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-6">
        <Tabs defaultValue="chat" className="space-y-4">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="chat">
              <MessageCircle className="h-4 w-4 mr-2" />
              Chat
            </TabsTrigger>
            <TabsTrigger value="search">
              <Search className="h-4 w-4 mr-2" />
              Busca
            </TabsTrigger>
            <TabsTrigger value="stats" onClick={loadStats}>
              <BarChart className="h-4 w-4 mr-2" />
              Estatísticas
            </TabsTrigger>
          </TabsList>

          {/* Tab: Chat */}
          <TabsContent value="chat" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Chat com IA</CardTitle>
                <CardDescription>
                  Converse com a MU sobre programação, tecnologia e mais
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4 max-h-96 overflow-y-auto mb-4 p-4 bg-gray-50 dark:bg-gray-900 rounded-lg">
                  {chatMessages.length === 0 ? (
                    <div className="text-center text-gray-500 py-8">
                      <Bot className="h-12 w-12 mx-auto mb-2 opacity-50" />
                      <p>Nenhuma mensagem ainda. Comece a conversar!</p>
                    </div>
                  ) : (
                    chatMessages.map((msg, idx) => (
                      <div
                        key={idx}
                        className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}
                      >
                        <div
                          className={`max-w-[80%] rounded-lg p-3 ${
                            msg.type === 'user'
                              ? 'bg-blue-600 text-white'
                              : msg.type === 'error'
                              ? 'bg-red-100 text-red-900 dark:bg-red-900 dark:text-red-100'
                              : 'bg-white dark:bg-gray-800 border'
                          }`}
                        >
                          <div className="flex items-start space-x-2">
                            {msg.type === 'ai' && <Bot className="h-5 w-5 mt-1 flex-shrink-0" />}
                            {msg.type === 'user' && <User className="h-5 w-5 mt-1 flex-shrink-0" />}
                            <div className="flex-1">
                              <p className="whitespace-pre-wrap">{msg.content}</p>
                              {msg.timestamp && (
                                <p className="text-xs opacity-70 mt-1">
                                  {new Date(msg.timestamp).toLocaleTimeString()}
                                </p>
                              )}
                            </div>
                          </div>
                        </div>
                      </div>
                    ))
                  )}
                  {isChatting && (
                    <div className="flex justify-start">
                      <div className="bg-white dark:bg-gray-800 border rounded-lg p-3">
                        <div className="flex items-center space-x-2">
                          <Bot className="h-5 w-5 animate-pulse" />
                          <span className="text-sm">MU está pensando...</span>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
                <div className="flex space-x-2">
                  <Textarea
                    placeholder="Digite sua mensagem..."
                    value={chatInput}
                    onChange={(e) => setChatInput(e.target.value)}
                    onKeyPress={(e) => {
                      if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault()
                        handleSendMessage()
                      }
                    }}
                    disabled={isChatting}
                    className="flex-1"
                    rows={2}
                  />
                  <Button 
                    onClick={handleSendMessage} 
                    disabled={isChatting || !chatInput.trim()}
                  >
                    <Send className="h-4 w-4" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Tab: Busca */}
          <TabsContent value="search" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Buscar na Base de Conhecimento</CardTitle>
                <CardDescription>
                  Pesquise documentos e informações armazenadas
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex space-x-2">
                  <Input
                    placeholder="Digite sua busca..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
                    disabled={isSearching}
                  />
                  <Button 
                    onClick={handleSearch} 
                    disabled={isSearching || !searchQuery.trim()}
                  >
                    {isSearching ? "Buscando..." : <Search className="h-4 w-4" />}
                  </Button>
                </div>

                {searchResults.length > 0 && (
                  <div className="space-y-3">
                    <h3 className="font-semibold">Resultados:</h3>
                    {searchResults.map((result, idx) => (
                      <Card key={idx}>
                        <CardHeader>
                          <CardTitle className="text-sm flex items-center justify-between">
                            <span>{result.filename}</span>
                            {result.relevance && (
                              <Badge variant="secondary">
                                Relevância: {result.relevance}
                              </Badge>
                            )}
                          </CardTitle>
                        </CardHeader>
                        <CardContent>
                          <p className="text-sm text-gray-600 dark:text-gray-400 whitespace-pre-wrap">
                            {result.content}
                          </p>
                          {result.created_at && (
                            <p className="text-xs text-gray-500 mt-2">
                              Adicionado em: {new Date(result.created_at).toLocaleString()}
                            </p>
                          )}
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                )}

                {searchResults.length === 0 && searchQuery && !isSearching && (
                  <Alert>
                    <AlertCircle className="h-4 w-4" />
                    <AlertDescription>
                      Nenhum resultado encontrado para "{searchQuery}"
                    </AlertDescription>
                  </Alert>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Tab: Estatísticas */}
          <TabsContent value="stats" className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center space-x-2">
                    <Database className="h-5 w-5" />
                    <span>Base de Conhecimento</span>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {stats ? (
                    <div className="space-y-2">
                      <p className="text-2xl font-bold">{stats.knowledge_base.total_documents}</p>
                      <p className="text-sm text-gray-600">Documentos armazenados</p>
                      <p className="text-sm text-gray-600">
                        Tamanho: {stats.knowledge_base.total_size_mb} MB
                      </p>
                    </div>
                  ) : (
                    <p className="text-gray-500">Carregando...</p>
                  )}
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center space-x-2">
                    <User className="h-5 w-5" />
                    <span>Usuários</span>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {stats ? (
                    <div className="space-y-2">
                      <p className="text-2xl font-bold">{stats.users.total}</p>
                      <p className="text-sm text-gray-600">Usuários registrados</p>
                      <p className="text-sm text-gray-600">
                        {stats.users.total_chat_sessions} conversas totais
                      </p>
                    </div>
                  ) : (
                    <p className="text-gray-500">Carregando...</p>
                  )}
                </CardContent>
              </Card>

              <Card className="md:col-span-2">
                <CardHeader>
                  <CardTitle className="flex items-center space-x-2">
                    <CheckCircle className="h-5 w-5" />
                    <span>Seu Perfil</span>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {stats?.current_user ? (
                    <div className="space-y-2">
                      <p><strong>Usuário:</strong> {stats.current_user.username}</p>
                      <p><strong>Conversas:</strong> {stats.current_user.chat_count}</p>
                    </div>
                  ) : (
                    <p className="text-gray-500">Carregando...</p>
                  )}
                </CardContent>
              </Card>
            </div>
          </TabsContent>
        </Tabs>
      </main>
    </div>
  )
}

export default App

