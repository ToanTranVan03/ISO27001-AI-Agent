from scripts.build_multitool_handover import render_local_markdown


def test_local_handover_links_preserve_their_own_relative_base():
    result=render_local_markdown('[Trace](trace.html) [JSON](../trial/results.json) [Nội dung](#noidung) [CI](https://github.com/example)')
    assert 'href="trace.html"' in result
    assert 'href="../trial/results.json"' in result
    assert 'href="#noidung"' in result
    assert 'href="https://github.com/example"' in result
