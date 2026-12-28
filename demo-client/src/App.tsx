
function generateCodeVerifier() {
  const array = new Uint8Array(32);

  crypto.getRandomValues(array);

  return Array.from(array)
    .map(byte => byte.toString(16).padStart(2, "0"))
    .join("");
}

async function generateCodeChallenge(verifier: string) {
  const encoder = new TextEncoder();

  const data = encoder.encode(verifier);

  const hash = await crypto.subtle.digest("SHA-256", data);

  const hashArray = Array.from(new Uint8Array(hash));

  const hashString = String.fromCharCode(...hashArray);

  const base64 = btoa(hashString);

  return base64
    .replace(/\+/g, "-")
    .replace(/\//g, "_")
    .replace(/=+$/, "");
}

function App() {
  const currentPath = window.location.pathname;

  // CALLBACK PAGE
  if (currentPath === "/callback") {
    const params = new URLSearchParams(window.location.search);

    const code = params.get("code");
    const state = params.get("state");
    const error = params.get("error");
    const verifier = state
      ? sessionStorage.getItem(`pkce_verifier_${state}`)
      : null;

    if (!code || !state || !verifier) {
      return (
        <main>
          <h1>Authorization Failed</h1>
          <p>Invalid or incomplete authorization response.</p>
        </main>
      );
    }
    if (error) {
      return (
        <main>
          <h1>Authorization Failed</h1>
          <p>{error}</p>
        </main>
      );
    }

    return (
      <main>
        <h1>AuthForge Callback</h1>

        <p>
          Authorization Code: {code ? "Received" : "Missing"}
        </p>

        <p>
          State: {state ? "Received" : "Missing"}
        </p>
      </main>
    );
  }

  // LOGIN FUNCTION
  const loginWithAuthForge = async () => {

    // 1. Generate PKCE verifier
    const verifier = generateCodeVerifier();

    // 2. Generate PKCE challenge
    const challenge = await generateCodeChallenge(verifier);

    // 3. Generate state and nonce
    const state = crypto.randomUUID();
    const nonce = crypto.randomUUID();

    // 4. Store verifier for the upcoming token exchange
    sessionStorage.setItem(`pkce_verifier_${state}`, verifier);

    // 5. Construct authorization request
    const params = new URLSearchParams({
      client_id: "demo-client",
      redirect_uri: "http://localhost:5173/callback",
      response_type: "code",
      scope: "openid profile email",
      state: state,
      nonce: nonce,
      code_challenge: challenge,
      code_challenge_method: "S256",
    });

    // 6. Redirect to AuthForge
    window.location.href =
      `http://localhost:8000/authorize?${params.toString()}`;
  };

  // LOGIN PAGE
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
