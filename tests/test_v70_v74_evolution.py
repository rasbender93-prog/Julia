import pytest
from jarvis.conversation_engine_v70 import prepare_turn
from jarvis.provider_ecosystem_v71 import prepare_shared_history, export_context_bundle, list_connectors
from jarvis.bci_lab_v72 import generate_synthetic_signal, extract_features, SAFE_STATUS
from jarvis.hardware_review_v73 import evaluation_template, score_documentation
from jarvis.multimodal_orchestrator_v74 import prepare_multimodal_session


def test_v70_conversation_uses_only_approved_memory_and_adaptive_guidance():
    result=prepare_turn('Olá, vamos continuar o projeto?', include_memory=False)
    assert result['context_memory']==[]
    assert result['personality']['identity']=='single_jarvis'
    assert result['memory_write_policy']=='propose_then_user_approve'


def test_v71_connectors_are_registry_only_and_import_requires_consent():
    assert all(x['status']=='not_configured' for x in list_connectors())
    with pytest.raises(PermissionError):
        prepare_shared_history('openai','Chat','conteúdo',user_authorized=False)
    item=prepare_shared_history('openai','Chat','conteúdo',user_authorized=True)
    assert item['status']=='awaiting_review' and item['execution_enabled'] is False
    with pytest.raises(PermissionError):
        export_context_bundle([],user_authorized=False)


def test_v72_synthetic_signal_processing_only():
    sig=generate_synthetic_signal(samples=128,frequency_hz=10)
    features=extract_features(sig)
    assert features['sample_count']==128
    assert features['clinical_interpretation'] is False
    assert SAFE_STATUS['hardware_io'] is False
    with pytest.raises(ValueError):
        extract_features({'samples':[0.0]*64,'source':'external_device','hardware_io':True})


def test_v73_hardware_review_is_documentary_not_safety_certification():
    record=evaluation_template('Exemplo de equipamento')
    score=score_documentation(record)
    assert record['evaluation_type']=='documentary_only'
    assert score['not_a_safety_rating'] is True
    assert record['prohibited_capabilities']['device_connection'] is False


def test_v74_multimodal_session_requires_explicit_consent_and_synthetic_bci():
    with pytest.raises(PermissionError):
        prepare_multimodal_session(inputs=[{'channel':'text','content':'oi'}],explicit_session_consent=False)
    with pytest.raises(ValueError):
        prepare_multimodal_session(inputs=[{'channel':'synthetic_bci','content':'select','source':'device'}],explicit_session_consent=True)
    session=prepare_multimodal_session(inputs=[{'channel':'text','content':'olá'}],explicit_session_consent=True)
    assert session['continuous_capture'] is False
    assert session['camera_access'] is False
    assert session['neural_hardware_access'] is False
