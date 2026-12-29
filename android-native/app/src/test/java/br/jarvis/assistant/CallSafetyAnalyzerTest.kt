package br.jarvis.assistant

import org.junit.Assert.*
import org.junit.Test

class CallSafetyAnalyzerTest {
    @Test fun emptyAndOversizedInputAreRejected() {
        assertFalse(CallSafetyAnalyzer.analyze("   ").getBoolean("ok"))
        assertFalse(CallSafetyAnalyzer.analyze("x".repeat(2001)).getBoolean("ok"))
    }

    @Test fun accentAndCaseInsensitiveCredentialSignalIsDetected() {
        val result = CallSafetyAnalyzer.analyze("Informe sua SENHA e código de verificação")
        assertEquals("atenção", result.getString("risk_level"))
        assertTrue(result.getJSONArray("signals").length() >= 1)
    }

    @Test fun multipleIndependentSignalsRaiseAttentionLevel() {
        val result = CallSafetyAnalyzer.analyze("Faça um PIX agora e instale um aplicativo para acesso remoto")
        assertEquals("alto", result.getString("risk_level"))
        assertTrue(result.getJSONArray("signals").length() >= 2)
    }

    @Test fun absenceOfKnownSignalsDoesNotClaimLegitimacy() {
        val result = CallSafetyAnalyzer.analyze("A pessoa informou o horário de atendimento da loja.")
        assertEquals("sem_indicios_claros", result.getString("risk_level"))
        assertTrue(result.getJSONArray("advice").getString(0).contains("não prova"))
        assertTrue(result.getString("disclaimer").contains("nem determina fraude com certeza"))
    }

    @Test fun outputExplicitlyStatesLocalPrivacy() {
        val result = CallSafetyAnalyzer.analyze("Solicitou meu CPF")
        assertTrue(result.getString("privacy").contains("nada é enviado ou armazenado"))
    }
}
