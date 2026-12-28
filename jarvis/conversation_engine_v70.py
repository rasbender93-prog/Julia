"""JARVIS 7.0: contextual conversational orchestration over approved memory."""
from .conversation_adaptation import build_response_guidance
from .memory_context import search_memory


def prepare_turn(message: str, memory_query: str | None = None, include_memory: bool = True) -> dict:
    message = (message or '').strip()
    if not message or len(message) > 12000:
        raise ValueError('Mensagem vazia ou acima do limite.')
    memories = search_memory(memory_query or message, limit=5) if include_memory else []
    # Only approved memory is returned by search_memory. No autonomous memory writes.
    context = [{'id': m['id'], 'scope': m['scope'], 'title': m['title'], 'content': m['content']}
               for m in memories]
    return {
        'message': message,
        'context_memory': context,
        'adaptation': build_response_guidance(message, '\n'.join(x['content'] for x in context)),
        'memory_write_policy': 'propose_then_user_approve',
        'personality': {'language': 'pt-BR', 'tone': 'adaptive', 'verbosity': 'contextual',
                        'humor': 'situational', 'empathy': 'respectful', 'identity': 'single_jarvis'}
    }
