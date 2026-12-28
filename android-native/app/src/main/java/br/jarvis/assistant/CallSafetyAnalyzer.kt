package br.jarvis.assistant

import org.json.JSONArray
import org.json.JSONObject
import java.text.Normalizer
import java.util.Locale

/** Educational, on-device analysis of text voluntarily entered by the user. */
internal object CallSafetyAnalyzer {
    private val signalPatterns = linkedMapOf(
        "pedido de senha, código ou autenticação" to listOf(
            "senha", "codigo de verificacao", "codigo sms", "token de acesso", "otp", "autenticacao"
        ),
        "pressão para transferir ou pagar imediatamente" to listOf(
            "transferencia imediata", "pix agora", "pague agora", "urgente", "nao desligue", "prazo de minutos"
        ),
        "pedido para instalar aplicativo ou permitir acesso remoto" to listOf(
            "acesso remoto", "anydesk", "teamviewer", "instale um aplicativo", "compartilhe a tela"
        ),
        "ameaça, segredo ou intimidação" to listOf(
            "vai ser preso", "policia vai", "nao conte a ninguem", "mantenha em segredo", "sua conta sera bloqueada"
        ),
        "pedido de dados bancários ou documentos" to listOf(
            "dados do cartao", "numero do cartao", "cvv", "documento", "cpf", "dados bancarios"
        )
    )

    fun analyze(description: String): JSONObject {
        val clean = description.trim()
        if (clean.isEmpty() || clean.length > 2000) {
            return JSONObject()
                .put("ok", false)
                .put("error", "Descreva a situação em até 2.000 caracteres, sem incluir dados pessoais.")
        }

        val normalized = Normalizer.normalize(clean.lowercase(Locale.ROOT), Normalizer.Form.NFD)
            .replace(Regex("\\p{Mn}+"), "")
        val found = signalPatterns.filterValues { terms -> terms.any { term -> normalized.contains(term) } }.keys.toList()
        val level = when {
            found.size >= 2 -> "alto"
            found.size == 1 -> "atenção"
            else -> "sem_indicios_claros"
        }
        val advice = if (found.isNotEmpty()) listOf(
            "Não informe senhas, códigos de autenticação ou dados bancários.",
            "Encerre a conversa se houver pressão e procure a organização por um canal oficial que você já conhece.",
            "Converse com um adulto de confiança antes de realizar pagamentos ou compartilhar informações."
        ) else listOf(
            "A análise não encontrou os sinais cadastrados, mas isso não prova que a ligação seja legítima.",
            "Não compartilhe dados pessoais ou códigos. Confirme solicitações por um canal oficial independente."
        )
        return JSONObject()
            .put("ok", true)
            .put("risk_level", level)
            .put("signals", JSONArray(found))
            .put("advice", JSONArray(advice))
            .put("privacy", "Análise local do texto digitado; nada é enviado ou armazenado.")
            .put("disclaimer", "Triagem educativa, não identifica o autor da ligação nem determina fraude com certeza.")
    }
}
