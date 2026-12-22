
function App() {

  const loginWithAuthForge = () => {

    const params = new URLSearchParams({
      client_id: "demo-client",
      redirect_uri: "http://localhost:3000/callback",
      response_type: "code",
      scope: "openid profile email",
      state: crypto.randomUUID(),
      nonce: crypto.randomUUID(),
    });

    window.location.href =
      `http://localhost:8000/authorize?${params.toString()}`;
  };

  return (
    <main>
      <h1>AuthForge</h1>
      <p>Your identity. Your control.</p>

      <button onClick={loginWithAuthForge}>
        Login with AuthForge
      </button>
    </main>
  );
}

export default App;
