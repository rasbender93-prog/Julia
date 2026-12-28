"""Safe BCI research sandbox: synthetic signals only, no hardware I/O."""
from dataclasses import dataclass, asdict

@dataclass(frozen=True)
class BCIStatus:
    enabled: bool = False
    mode: str = "synthetic_only"
    hardware_connected: bool = False
    neural_stimulation: bool = False
    allowed_outputs: tuple = ("screen", "text", "audio", "commercial_haptic_peripheral")

def status():
    return asdict(BCIStatus())

def validate_command(command: str, confidence: float, signal_quality: float):
    allowed = {"next", "previous", "select", "cancel"}
    if command not in allowed:
        return {"accepted": False, "reason": "command_not_allowed"}
    if not 0.0 <= confidence <= 1.0 or not 0.0 <= signal_quality <= 1.0:
        raise ValueError("Confidence and quality must be between 0 and 1.")
    if confidence < 0.90 or signal_quality < 0.90:
        return {"accepted": False, "reason": "low_confidence_or_signal_quality"}
    return {"accepted": True, "command": command, "requires_confirmation": True}
