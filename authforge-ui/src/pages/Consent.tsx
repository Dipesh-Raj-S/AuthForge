
import { useEffect, useState } from "react";

function Consent() {

    const [clientName, setClientName] = useState("");
    const [scopes, setScopes] = useState<string[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {

        async function fetchConsentDetails() {
            try {
                const response = await fetch(
                    "http://localhost:8000/consent/details",
                    {
                        method: "GET",
                        credentials: "include"
                    }
                );

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(data.detail || "Failed to fetch consent details");
                }

                setClientName(data.client_name);
                setScopes(data.scopes);

            } catch (error) {
                setError(
                    error instanceof Error
                        ? error.message
                        : "Something went wrong"
                );
            } finally {
                setLoading(false);
            }
        }

        fetchConsentDetails();

    }, []);

    if (loading) {
        return <h2>Loading consent details...</h2>;
    }

    if (error) {
        return <p>{error}</p>;
    }

    return (
        <div>
            <h1>Authorization Request</h1>

            <h2>{clientName}</h2>

            <p>This application is requesting access to:</p>

            <ul>
                {scopes.map((scope) => (
                    <li key={scope}>{scope}</li>
                ))}
            </ul>
        </div>
    );
}

export default Consent;
