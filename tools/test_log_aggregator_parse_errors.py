import json
import subprocess
import sys
import tempfile
from pathlib import Path


def test_parse_error_report_records_sanitized_json_failures():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        log_path = tmp_path / "app.jsonl"
        output_path = tmp_path / "report.json"
        parse_error_path = tmp_path / "parse-errors.json"
        log_path.write_text(
            '\n'.join(
                [
                    '{"timestamp":1780000000,"level":"info","service":"api","message":"ok"}',
                    '{"timestamp":"2026-06-27T10:01:00","level":"error","password":"super-secret"',
                ]
            )
            + "\n"
        )

        result = subprocess.run(
            [
                sys.executable,
                "tools/log_aggregator.py",
                "--input",
                str(log_path),
                "--output",
                str(output_path),
                "--parse-error-report",
                str(parse_error_path),
            ],
            check=False,
            capture_output=True,
            text=True,
        )

        assert result.returncode == 0, result.stderr
        assert output_path.exists()
        errors = json.loads(parse_error_path.read_text())
        assert errors == [
            {
                "parser_type": "json",
                "file_path": str(log_path),
                "line_number": 2,
                "message": "Malformed JSON log record",
                "error": "JSON syntax error",
            }
        ]
        assert "super-secret" not in parse_error_path.read_text()
        assert "password" not in parse_error_path.read_text()


if __name__ == "__main__":
    test_parse_error_report_records_sanitized_json_failures()
