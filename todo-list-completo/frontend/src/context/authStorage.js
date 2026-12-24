const CHAVE_TOKEN = 'todolist:token' 
function lerToken() { 
return localStorage.getItem(CHAVE_TOKEN) 
} 
function persistirToken(token) { 
if (token) { 
localStorage.setItem(CHAVE_TOKEN, token) 
} else { 
localStorage.removeItem(CHAVE_TOKEN) 
} 
} 
export { lerToken, persistirToken }