from core.models.content_packet import ContentPacket

def test_content_packet_defaults():
    packet = ContentPacket(
        content_id="c1",
        trend_id="t1",
        language="en",
        category="tech",
        angle="informative",
        priority_score=9.5
    )
    assert packet.content_id == "c1"
    assert isinstance(packet.story, dict)
    assert len(packet.story) == 0
