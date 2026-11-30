// Transport-neutral contract. The parent supplies an authenticated adapter.
export interface ContextRequest {
 tenant_id: string;
 actor_id: string;
 repository: string;
 revision: string;
 correlation_id: string;
 query: string;
 max_bytes?: number;
}
export interface ContextEnvelope {
 schema_version: 1;
 tenant_id: string;
 actor_id: string;
 repository: string;
 revision: string;
 correlation_id: string;
 context: unknown;
}
export interface ContextTransport {
 retrieve(request: ContextRequest): Promise<unknown>;
}
export async function retrieveContext(transport: ContextTransport, request: ContextRequest): Promise<ContextEnvelope> {
 const raw = await transport.retrieve(request);
 if (!raw || typeof raw !== "object" || Array.isArray(raw)) throw new Error("INVALID_ENVELOPE");
 const r = raw as Record<string, unknown>;
 if (r.schema_version !== 1 || r.tenant_id !== request.tenant_id ||
     r.actor_id !== request.actor_id || r.repository !== request.repository ||
     r.revision !== request.revision || r.correlation_id !== request.correlation_id ||
     !r.context || typeof r.context !== "object" || Array.isArray(r.context)) {
   throw new Error("CONTEXT_SCOPE_MISMATCH");
 }
 // Nested evidence remains unknown until validated by the parent.
 return r as unknown as ContextEnvelope;
}
