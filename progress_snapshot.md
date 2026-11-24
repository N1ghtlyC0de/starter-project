## Git
d049777 feat: bdd-acceptance agent skill
94dd98c feat: hexagonal-architecture agent skill
996daec docs: constitution v1.0.1 concise
776f4b6 docs: ADR-001 SQLite stdlib, accept ADR-003
123de4d docs: amend constitution to v1.0.0 (initial ratification from docs/constitution.md + ADR-003)
e1c83fa feat: 001 triage hexagonal first cut
3b4e5f4 docs: spec 001 manual
36b2242 docs: MADR template, ADR-003, constitution
87251cf docs: AGENTS.md and ROADMAP
0bd74dd Initial commit
?? progress_snapshot.md

## File tree
./.gitignore
./.opencode/commands/speckit.analyze.md
./.opencode/commands/speckit.checklist.md
./.opencode/commands/speckit.clarify.md
./.opencode/commands/speckit.constitution.md
./.opencode/commands/speckit.converge.md
./.opencode/commands/speckit.implement.md
./.opencode/commands/speckit.plan.md
./.opencode/commands/speckit.specify.md
./.opencode/commands/speckit.tasks.md
./.opencode/skills/bdd-acceptance/SKILL.md
./.opencode/skills/hexagonal-architecture/SKILL.md
./.specify/.gitignore
./.specify/init-options.json
./.specify/integration.json
./.specify/integrations/opencode.manifest.json
./.specify/integrations/speckit.manifest.json
./.specify/memory/.constitution-template.json
./.specify/memory/constitution.md
./.specify/scripts/bash/check-prerequisites.sh
./.specify/scripts/bash/common.sh
./.specify/scripts/bash/create-new-feature.sh
./.specify/scripts/bash/markdown_sections.py
./.specify/scripts/bash/resolve-template.sh
./.specify/scripts/bash/setup-plan.sh
./.specify/scripts/bash/setup-tasks.sh
./.specify/templates/checklist-template.md
./.specify/templates/constitution-template.md
./.specify/templates/plan-template.md
./.specify/templates/spec-template.md
./.specify/templates/tasks-template.md
./.specify/workflows/speckit/workflow.yml
./.specify/workflows/workflow-registry.json
./.venv-win/.gitignore
./.venv-win/.lock
./.venv-win/CACHEDIR.TAG
./.venv-win/Lib/site-packages/_pytest/__init__.py
./.venv-win/Lib/site-packages/_pytest/_argcomplete.py
./.venv-win/Lib/site-packages/_pytest/_code/__init__.py
./.venv-win/Lib/site-packages/_pytest/_code/code.py
./.venv-win/Lib/site-packages/_pytest/_code/source.py
./.venv-win/Lib/site-packages/_pytest/_io/__init__.py
./.venv-win/Lib/site-packages/_pytest/_io/pprint.py
./.venv-win/Lib/site-packages/_pytest/_io/saferepr.py
./.venv-win/Lib/site-packages/_pytest/_io/terminalwriter.py
./.venv-win/Lib/site-packages/_pytest/_io/wcwidth.py
./.venv-win/Lib/site-packages/_pytest/_py/__init__.py
./.venv-win/Lib/site-packages/_pytest/_py/error.py
./.venv-win/Lib/site-packages/_pytest/_py/path.py
./.venv-win/Lib/site-packages/_pytest/_version.py
./.venv-win/Lib/site-packages/_pytest/approx.py
./.venv-win/Lib/site-packages/_pytest/assertion/__init__.py
./.venv-win/Lib/site-packages/_pytest/assertion/_compare_any.py
./.venv-win/Lib/site-packages/_pytest/assertion/_compare_mapping.py
./.venv-win/Lib/site-packages/_pytest/assertion/_compare_sequence.py
./.venv-win/Lib/site-packages/_pytest/assertion/_compare_set.py
./.venv-win/Lib/site-packages/_pytest/assertion/_guards.py
./.venv-win/Lib/site-packages/_pytest/assertion/_typing.py
./.venv-win/Lib/site-packages/_pytest/assertion/compare_text.py
./.venv-win/Lib/site-packages/_pytest/assertion/highlight.py
./.venv-win/Lib/site-packages/_pytest/assertion/rewrite.py
./.venv-win/Lib/site-packages/_pytest/assertion/truncate.py
./.venv-win/Lib/site-packages/_pytest/assertion/util.py
./.venv-win/Lib/site-packages/_pytest/cacheprovider.py
./.venv-win/Lib/site-packages/_pytest/capture.py
./.venv-win/Lib/site-packages/_pytest/compat.py
./.venv-win/Lib/site-packages/_pytest/config/__init__.py
./.venv-win/Lib/site-packages/_pytest/config/argparsing.py
./.venv-win/Lib/site-packages/_pytest/config/exceptions.py
./.venv-win/Lib/site-packages/_pytest/config/findpaths.py
./.venv-win/Lib/site-packages/_pytest/debugging.py
./.venv-win/Lib/site-packages/_pytest/deprecated.py
./.venv-win/Lib/site-packages/_pytest/doctest.py
./.venv-win/Lib/site-packages/_pytest/faulthandler.py
./.venv-win/Lib/site-packages/_pytest/fixtures.py
./.venv-win/Lib/site-packages/_pytest/freeze_support.py
./.venv-win/Lib/site-packages/_pytest/helpconfig.py
./.venv-win/Lib/site-packages/_pytest/hookspec.py
./.venv-win/Lib/site-packages/_pytest/junitxml.py
./.venv-win/Lib/site-packages/_pytest/legacypath.py
./.venv-win/Lib/site-packages/_pytest/logging.py
./.venv-win/Lib/site-packages/_pytest/main.py
./.venv-win/Lib/site-packages/_pytest/mark/__init__.py
./.venv-win/Lib/site-packages/_pytest/mark/expression.py
./.venv-win/Lib/site-packages/_pytest/mark/structures.py
./.venv-win/Lib/site-packages/_pytest/monkeypatch.py
./.venv-win/Lib/site-packages/_pytest/nodeid.py
./.venv-win/Lib/site-packages/_pytest/nodes.py
./.venv-win/Lib/site-packages/_pytest/outcomes.py
./.venv-win/Lib/site-packages/_pytest/pastebin.py
./.venv-win/Lib/site-packages/_pytest/pathlib.py
./.venv-win/Lib/site-packages/_pytest/py.typed
./.venv-win/Lib/site-packages/_pytest/pytester.py
./.venv-win/Lib/site-packages/_pytest/pytester_assertions.py
./.venv-win/Lib/site-packages/_pytest/python.py
./.venv-win/Lib/site-packages/_pytest/raises.py
./.venv-win/Lib/site-packages/_pytest/recwarn.py
./.venv-win/Lib/site-packages/_pytest/reports.py
./.venv-win/Lib/site-packages/_pytest/runner.py
./.venv-win/Lib/site-packages/_pytest/scope.py
./.venv-win/Lib/site-packages/_pytest/setuponly.py
./.venv-win/Lib/site-packages/_pytest/setupplan.py
./.venv-win/Lib/site-packages/_pytest/skipping.py
./.venv-win/Lib/site-packages/_pytest/stash.py
./.venv-win/Lib/site-packages/_pytest/stepwise.py
./.venv-win/Lib/site-packages/_pytest/subtests.py
./.venv-win/Lib/site-packages/_pytest/terminal.py
./.venv-win/Lib/site-packages/_pytest/terminalprogress.py
./.venv-win/Lib/site-packages/_pytest/threadexception.py
./.venv-win/Lib/site-packages/_pytest/timing.py
./.venv-win/Lib/site-packages/_pytest/tmpdir.py
./.venv-win/Lib/site-packages/_pytest/tracemalloc.py
./.venv-win/Lib/site-packages/_pytest/unittest.py
./.venv-win/Lib/site-packages/_pytest/unraisableexception.py
./.venv-win/Lib/site-packages/_pytest/warning_types.py
./.venv-win/Lib/site-packages/_pytest/warnings.py
./.venv-win/Lib/site-packages/annotated_doc-0.0.7.dist-info/INSTALLER
./.venv-win/Lib/site-packages/annotated_doc-0.0.7.dist-info/METADATA
./.venv-win/Lib/site-packages/annotated_doc-0.0.7.dist-info/RECORD
./.venv-win/Lib/site-packages/annotated_doc-0.0.7.dist-info/REQUESTED
./.venv-win/Lib/site-packages/annotated_doc-0.0.7.dist-info/WHEEL
./.venv-win/Lib/site-packages/annotated_doc-0.0.7.dist-info/entry_points.txt
./.venv-win/Lib/site-packages/annotated_doc-0.0.7.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/annotated_doc/__init__.py
./.venv-win/Lib/site-packages/annotated_doc/main.py
./.venv-win/Lib/site-packages/annotated_doc/py.typed
./.venv-win/Lib/site-packages/annotated_types-0.8.0.dist-info/INSTALLER
./.venv-win/Lib/site-packages/annotated_types-0.8.0.dist-info/METADATA
./.venv-win/Lib/site-packages/annotated_types-0.8.0.dist-info/RECORD
./.venv-win/Lib/site-packages/annotated_types-0.8.0.dist-info/REQUESTED
./.venv-win/Lib/site-packages/annotated_types-0.8.0.dist-info/WHEEL
./.venv-win/Lib/site-packages/annotated_types-0.8.0.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/annotated_types/__init__.py
./.venv-win/Lib/site-packages/annotated_types/py.typed
./.venv-win/Lib/site-packages/annotated_types/test_cases.py
./.venv-win/Lib/site-packages/anyio-4.16.0.dist-info/INSTALLER
./.venv-win/Lib/site-packages/anyio-4.16.0.dist-info/METADATA
./.venv-win/Lib/site-packages/anyio-4.16.0.dist-info/RECORD
./.venv-win/Lib/site-packages/anyio-4.16.0.dist-info/REQUESTED
./.venv-win/Lib/site-packages/anyio-4.16.0.dist-info/WHEEL
./.venv-win/Lib/site-packages/anyio-4.16.0.dist-info/entry_points.txt
./.venv-win/Lib/site-packages/anyio-4.16.0.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/anyio-4.16.0.dist-info/top_level.txt
./.venv-win/Lib/site-packages/anyio/__init__.py
./.venv-win/Lib/site-packages/anyio/_backends/__init__.py
./.venv-win/Lib/site-packages/anyio/_backends/_asyncio.py
./.venv-win/Lib/site-packages/anyio/_backends/_trio.py
./.venv-win/Lib/site-packages/anyio/_core/__init__.py
./.venv-win/Lib/site-packages/anyio/_core/_asyncio_selector_thread.py
./.venv-win/Lib/site-packages/anyio/_core/_concurrency_utils.py
./.venv-win/Lib/site-packages/anyio/_core/_contextmanagers.py
./.venv-win/Lib/site-packages/anyio/_core/_eventloop.py
./.venv-win/Lib/site-packages/anyio/_core/_exceptions.py
./.venv-win/Lib/site-packages/anyio/_core/_fileio.py
./.venv-win/Lib/site-packages/anyio/_core/_futures.py
./.venv-win/Lib/site-packages/anyio/_core/_resources.py
./.venv-win/Lib/site-packages/anyio/_core/_signals.py
./.venv-win/Lib/site-packages/anyio/_core/_sockets.py
./.venv-win/Lib/site-packages/anyio/_core/_streams.py
./.venv-win/Lib/site-packages/anyio/_core/_subprocesses.py
./.venv-win/Lib/site-packages/anyio/_core/_synchronization.py
./.venv-win/Lib/site-packages/anyio/_core/_tasks.py
./.venv-win/Lib/site-packages/anyio/_core/_tempfile.py
./.venv-win/Lib/site-packages/anyio/_core/_testing.py
./.venv-win/Lib/site-packages/anyio/_core/_typedattr.py
./.venv-win/Lib/site-packages/anyio/_lazyimport.py
./.venv-win/Lib/site-packages/anyio/abc/__init__.py
./.venv-win/Lib/site-packages/anyio/abc/_eventloop.py
./.venv-win/Lib/site-packages/anyio/abc/_resources.py
./.venv-win/Lib/site-packages/anyio/abc/_sockets.py
./.venv-win/Lib/site-packages/anyio/abc/_streams.py
./.venv-win/Lib/site-packages/anyio/abc/_subprocesses.py
./.venv-win/Lib/site-packages/anyio/abc/_tasks.py
./.venv-win/Lib/site-packages/anyio/abc/_testing.py
./.venv-win/Lib/site-packages/anyio/from_thread.py
./.venv-win/Lib/site-packages/anyio/functools.py
./.venv-win/Lib/site-packages/anyio/itertools.py
./.venv-win/Lib/site-packages/anyio/lowlevel.py
./.venv-win/Lib/site-packages/anyio/py.typed
./.venv-win/Lib/site-packages/anyio/pytest_plugin.py
./.venv-win/Lib/site-packages/anyio/streams/__init__.py
./.venv-win/Lib/site-packages/anyio/streams/buffered.py
./.venv-win/Lib/site-packages/anyio/streams/file.py
./.venv-win/Lib/site-packages/anyio/streams/memory.py
./.venv-win/Lib/site-packages/anyio/streams/stapled.py
./.venv-win/Lib/site-packages/anyio/streams/text.py
./.venv-win/Lib/site-packages/anyio/streams/tls.py
./.venv-win/Lib/site-packages/anyio/to_interpreter.py
./.venv-win/Lib/site-packages/anyio/to_process.py
./.venv-win/Lib/site-packages/anyio/to_thread.py
./.venv-win/Lib/site-packages/certifi-2026.10.23.dist-info/INSTALLER
./.venv-win/Lib/site-packages/certifi-2026.10.23.dist-info/METADATA
./.venv-win/Lib/site-packages/certifi-2026.10.23.dist-info/RECORD
./.venv-win/Lib/site-packages/certifi-2026.10.23.dist-info/REQUESTED
./.venv-win/Lib/site-packages/certifi-2026.10.23.dist-info/WHEEL
./.venv-win/Lib/site-packages/certifi-2026.10.23.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/certifi-2026.10.23.dist-info/top_level.txt
./.venv-win/Lib/site-packages/certifi/__init__.py
./.venv-win/Lib/site-packages/certifi/__main__.py
./.venv-win/Lib/site-packages/certifi/cacert.pem
./.venv-win/Lib/site-packages/certifi/core.py
./.venv-win/Lib/site-packages/certifi/py.typed
./.venv-win/Lib/site-packages/certifi/tests/__init__.py
./.venv-win/Lib/site-packages/certifi/tests/test_certify.py
./.venv-win/Lib/site-packages/charset_normalizer-3.5.2.dist-info/INSTALLER
./.venv-win/Lib/site-packages/charset_normalizer-3.5.2.dist-info/METADATA
./.venv-win/Lib/site-packages/charset_normalizer-3.5.2.dist-info/RECORD
./.venv-win/Lib/site-packages/charset_normalizer-3.5.2.dist-info/REQUESTED
./.venv-win/Lib/site-packages/charset_normalizer-3.5.2.dist-info/WHEEL
./.venv-win/Lib/site-packages/charset_normalizer-3.5.2.dist-info/entry_points.txt
./.venv-win/Lib/site-packages/charset_normalizer-3.5.2.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/charset_normalizer-3.5.2.dist-info/top_level.txt
./.venv-win/Lib/site-packages/charset_normalizer/__init__.py
./.venv-win/Lib/site-packages/charset_normalizer/__main__.py
./.venv-win/Lib/site-packages/charset_normalizer/api.py
./.venv-win/Lib/site-packages/charset_normalizer/cd.cp315-win_amd64.pyd
./.venv-win/Lib/site-packages/charset_normalizer/cd.py
./.venv-win/Lib/site-packages/charset_normalizer/cli/__init__.py
./.venv-win/Lib/site-packages/charset_normalizer/cli/__main__.py
./.venv-win/Lib/site-packages/charset_normalizer/constant.py
./.venv-win/Lib/site-packages/charset_normalizer/legacy.py
./.venv-win/Lib/site-packages/charset_normalizer/md.cp315-win_amd64.pyd
./.venv-win/Lib/site-packages/charset_normalizer/md.py
./.venv-win/Lib/site-packages/charset_normalizer/models.py
./.venv-win/Lib/site-packages/charset_normalizer/py.typed
./.venv-win/Lib/site-packages/charset_normalizer/utils.py
./.venv-win/Lib/site-packages/charset_normalizer/version.py
./.venv-win/Lib/site-packages/click-8.5.1.dist-info/INSTALLER
./.venv-win/Lib/site-packages/click-8.5.1.dist-info/METADATA
./.venv-win/Lib/site-packages/click-8.5.1.dist-info/RECORD
./.venv-win/Lib/site-packages/click-8.5.1.dist-info/REQUESTED
./.venv-win/Lib/site-packages/click-8.5.1.dist-info/WHEEL
./.venv-win/Lib/site-packages/click-8.5.1.dist-info/licenses/LICENSE.txt
./.venv-win/Lib/site-packages/click/__init__.py
./.venv-win/Lib/site-packages/click/_compat.py
./.venv-win/Lib/site-packages/click/_termui_impl.py
./.venv-win/Lib/site-packages/click/_textwrap.py
./.venv-win/Lib/site-packages/click/_utils.py
./.venv-win/Lib/site-packages/click/_winconsole.py
./.venv-win/Lib/site-packages/click/core.py
./.venv-win/Lib/site-packages/click/decorators.py
./.venv-win/Lib/site-packages/click/exceptions.py
./.venv-win/Lib/site-packages/click/formatting.py
./.venv-win/Lib/site-packages/click/globals.py
./.venv-win/Lib/site-packages/click/parser.py
./.venv-win/Lib/site-packages/click/py.typed
./.venv-win/Lib/site-packages/click/shell_completion.py
./.venv-win/Lib/site-packages/click/termui.py
./.venv-win/Lib/site-packages/click/testing.py
./.venv-win/Lib/site-packages/click/types.py
./.venv-win/Lib/site-packages/click/utils.py
./.venv-win/Lib/site-packages/colorama-0.4.6.dist-info/INSTALLER
./.venv-win/Lib/site-packages/colorama-0.4.6.dist-info/METADATA
./.venv-win/Lib/site-packages/colorama-0.4.6.dist-info/RECORD
./.venv-win/Lib/site-packages/colorama-0.4.6.dist-info/REQUESTED
./.venv-win/Lib/site-packages/colorama-0.4.6.dist-info/WHEEL
./.venv-win/Lib/site-packages/colorama-0.4.6.dist-info/licenses/LICENSE.txt
./.venv-win/Lib/site-packages/colorama/__init__.py
./.venv-win/Lib/site-packages/colorama/ansi.py
./.venv-win/Lib/site-packages/colorama/ansitowin32.py
./.venv-win/Lib/site-packages/colorama/initialise.py
./.venv-win/Lib/site-packages/colorama/tests/__init__.py
./.venv-win/Lib/site-packages/colorama/tests/ansi_test.py
./.venv-win/Lib/site-packages/colorama/tests/ansitowin32_test.py
./.venv-win/Lib/site-packages/colorama/tests/initialise_test.py
./.venv-win/Lib/site-packages/colorama/tests/isatty_test.py
./.venv-win/Lib/site-packages/colorama/tests/utils.py
./.venv-win/Lib/site-packages/colorama/tests/winterm_test.py
./.venv-win/Lib/site-packages/colorama/win32.py
./.venv-win/Lib/site-packages/colorama/winterm.py
./.venv-win/Lib/site-packages/fastapi-0.165.0.dist-info/INSTALLER
./.venv-win/Lib/site-packages/fastapi-0.165.0.dist-info/METADATA
./.venv-win/Lib/site-packages/fastapi-0.165.0.dist-info/RECORD
./.venv-win/Lib/site-packages/fastapi-0.165.0.dist-info/REQUESTED
./.venv-win/Lib/site-packages/fastapi-0.165.0.dist-info/WHEEL
./.venv-win/Lib/site-packages/fastapi-0.165.0.dist-info/entry_points.txt
./.venv-win/Lib/site-packages/fastapi-0.165.0.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/fastapi/.agents/skills/fastapi/SKILL.md
./.venv-win/Lib/site-packages/fastapi/.agents/skills/fastapi/references/dependencies.md
./.venv-win/Lib/site-packages/fastapi/.agents/skills/fastapi/references/fastapi-cloud.md
./.venv-win/Lib/site-packages/fastapi/.agents/skills/fastapi/references/other-tools.md
./.venv-win/Lib/site-packages/fastapi/.agents/skills/fastapi/references/parameter-models.md
./.venv-win/Lib/site-packages/fastapi/.agents/skills/fastapi/references/path-operations.md
./.venv-win/Lib/site-packages/fastapi/.agents/skills/fastapi/references/pydantic.md
./.venv-win/Lib/site-packages/fastapi/.agents/skills/fastapi/references/responses.md
./.venv-win/Lib/site-packages/fastapi/.agents/skills/fastapi/references/streaming.md
./.venv-win/Lib/site-packages/fastapi/__init__.py
./.venv-win/Lib/site-packages/fastapi/__main__.py
./.venv-win/Lib/site-packages/fastapi/_body_limit.py
./.venv-win/Lib/site-packages/fastapi/_compat/__init__.py
./.venv-win/Lib/site-packages/fastapi/_compat/shared.py
./.venv-win/Lib/site-packages/fastapi/_compat/v2.py
./.venv-win/Lib/site-packages/fastapi/_form_limits.py
./.venv-win/Lib/site-packages/fastapi/applications.py
./.venv-win/Lib/site-packages/fastapi/background.py
./.venv-win/Lib/site-packages/fastapi/cli.py
./.venv-win/Lib/site-packages/fastapi/concurrency.py
./.venv-win/Lib/site-packages/fastapi/datastructures.py
./.venv-win/Lib/site-packages/fastapi/dependencies/__init__.py
./.venv-win/Lib/site-packages/fastapi/dependencies/models.py
./.venv-win/Lib/site-packages/fastapi/dependencies/utils.py
./.venv-win/Lib/site-packages/fastapi/encoders.py
./.venv-win/Lib/site-packages/fastapi/exception_handlers.py
./.venv-win/Lib/site-packages/fastapi/exceptions.py
./.venv-win/Lib/site-packages/fastapi/logger.py
./.venv-win/Lib/site-packages/fastapi/middleware/__init__.py
./.venv-win/Lib/site-packages/fastapi/middleware/asyncexitstack.py
./.venv-win/Lib/site-packages/fastapi/middleware/cors.py
./.venv-win/Lib/site-packages/fastapi/middleware/gzip.py
./.venv-win/Lib/site-packages/fastapi/middleware/httpsredirect.py
./.venv-win/Lib/site-packages/fastapi/middleware/trustedhost.py
./.venv-win/Lib/site-packages/fastapi/middleware/wsgi.py
./.venv-win/Lib/site-packages/fastapi/openapi/__init__.py
./.venv-win/Lib/site-packages/fastapi/openapi/constants.py
./.venv-win/Lib/site-packages/fastapi/openapi/docs.py
./.venv-win/Lib/site-packages/fastapi/openapi/models.py
./.venv-win/Lib/site-packages/fastapi/openapi/utils.py
./.venv-win/Lib/site-packages/fastapi/param_functions.py
./.venv-win/Lib/site-packages/fastapi/params.py
./.venv-win/Lib/site-packages/fastapi/py.typed
./.venv-win/Lib/site-packages/fastapi/requests.py
./.venv-win/Lib/site-packages/fastapi/responses.py
./.venv-win/Lib/site-packages/fastapi/routing.py
./.venv-win/Lib/site-packages/fastapi/security/__init__.py
./.venv-win/Lib/site-packages/fastapi/security/api_key.py
./.venv-win/Lib/site-packages/fastapi/security/base.py
./.venv-win/Lib/site-packages/fastapi/security/http.py
./.venv-win/Lib/site-packages/fastapi/security/oauth2.py
./.venv-win/Lib/site-packages/fastapi/security/open_id_connect_url.py
./.venv-win/Lib/site-packages/fastapi/security/utils.py
./.venv-win/Lib/site-packages/fastapi/sse.py
./.venv-win/Lib/site-packages/fastapi/staticfiles.py
./.venv-win/Lib/site-packages/fastapi/telemetry/__init__.py
./.venv-win/Lib/site-packages/fastapi/telemetry/_api.py
./.venv-win/Lib/site-packages/fastapi/telemetry/_asgi.py
./.venv-win/Lib/site-packages/fastapi/telemetry/_runtime.py
./.venv-win/Lib/site-packages/fastapi/templating.py
./.venv-win/Lib/site-packages/fastapi/testclient.py
./.venv-win/Lib/site-packages/fastapi/types.py
./.venv-win/Lib/site-packages/fastapi/utils.py
./.venv-win/Lib/site-packages/fastapi/websockets.py
./.venv-win/Lib/site-packages/h11-0.16.0.dist-info/INSTALLER
./.venv-win/Lib/site-packages/h11-0.16.0.dist-info/METADATA
./.venv-win/Lib/site-packages/h11-0.16.0.dist-info/RECORD
./.venv-win/Lib/site-packages/h11-0.16.0.dist-info/REQUESTED
./.venv-win/Lib/site-packages/h11-0.16.0.dist-info/WHEEL
./.venv-win/Lib/site-packages/h11-0.16.0.dist-info/licenses/LICENSE.txt
./.venv-win/Lib/site-packages/h11-0.16.0.dist-info/top_level.txt
./.venv-win/Lib/site-packages/h11/__init__.py
./.venv-win/Lib/site-packages/h11/_abnf.py
./.venv-win/Lib/site-packages/h11/_connection.py
./.venv-win/Lib/site-packages/h11/_events.py
./.venv-win/Lib/site-packages/h11/_headers.py
./.venv-win/Lib/site-packages/h11/_readers.py
./.venv-win/Lib/site-packages/h11/_receivebuffer.py
./.venv-win/Lib/site-packages/h11/_state.py
./.venv-win/Lib/site-packages/h11/_util.py
./.venv-win/Lib/site-packages/h11/_version.py
./.venv-win/Lib/site-packages/h11/_writers.py
./.venv-win/Lib/site-packages/h11/py.typed
./.venv-win/Lib/site-packages/httpcore-1.0.9.dist-info/INSTALLER
./.venv-win/Lib/site-packages/httpcore-1.0.9.dist-info/METADATA
./.venv-win/Lib/site-packages/httpcore-1.0.9.dist-info/RECORD
./.venv-win/Lib/site-packages/httpcore-1.0.9.dist-info/REQUESTED
./.venv-win/Lib/site-packages/httpcore-1.0.9.dist-info/WHEEL
./.venv-win/Lib/site-packages/httpcore-1.0.9.dist-info/licenses/LICENSE.md
./.venv-win/Lib/site-packages/httpcore/__init__.py
./.venv-win/Lib/site-packages/httpcore/_api.py
./.venv-win/Lib/site-packages/httpcore/_async/__init__.py
./.venv-win/Lib/site-packages/httpcore/_async/connection.py
./.venv-win/Lib/site-packages/httpcore/_async/connection_pool.py
./.venv-win/Lib/site-packages/httpcore/_async/http11.py
./.venv-win/Lib/site-packages/httpcore/_async/http2.py
./.venv-win/Lib/site-packages/httpcore/_async/http_proxy.py
./.venv-win/Lib/site-packages/httpcore/_async/interfaces.py
./.venv-win/Lib/site-packages/httpcore/_async/socks_proxy.py
./.venv-win/Lib/site-packages/httpcore/_backends/__init__.py
./.venv-win/Lib/site-packages/httpcore/_backends/anyio.py
./.venv-win/Lib/site-packages/httpcore/_backends/auto.py
./.venv-win/Lib/site-packages/httpcore/_backends/base.py
./.venv-win/Lib/site-packages/httpcore/_backends/mock.py
./.venv-win/Lib/site-packages/httpcore/_backends/sync.py
./.venv-win/Lib/site-packages/httpcore/_backends/trio.py
./.venv-win/Lib/site-packages/httpcore/_exceptions.py
./.venv-win/Lib/site-packages/httpcore/_models.py
./.venv-win/Lib/site-packages/httpcore/_ssl.py
./.venv-win/Lib/site-packages/httpcore/_sync/__init__.py
./.venv-win/Lib/site-packages/httpcore/_sync/connection.py
./.venv-win/Lib/site-packages/httpcore/_sync/connection_pool.py
./.venv-win/Lib/site-packages/httpcore/_sync/http11.py
./.venv-win/Lib/site-packages/httpcore/_sync/http2.py
./.venv-win/Lib/site-packages/httpcore/_sync/http_proxy.py
./.venv-win/Lib/site-packages/httpcore/_sync/interfaces.py
./.venv-win/Lib/site-packages/httpcore/_sync/socks_proxy.py
./.venv-win/Lib/site-packages/httpcore/_synchronization.py
./.venv-win/Lib/site-packages/httpcore/_trace.py
./.venv-win/Lib/site-packages/httpcore/_utils.py
./.venv-win/Lib/site-packages/httpcore/py.typed
./.venv-win/Lib/site-packages/httpx-0.28.1.dist-info/INSTALLER
./.venv-win/Lib/site-packages/httpx-0.28.1.dist-info/METADATA
./.venv-win/Lib/site-packages/httpx-0.28.1.dist-info/RECORD
./.venv-win/Lib/site-packages/httpx-0.28.1.dist-info/REQUESTED
./.venv-win/Lib/site-packages/httpx-0.28.1.dist-info/WHEEL
./.venv-win/Lib/site-packages/httpx-0.28.1.dist-info/entry_points.txt
./.venv-win/Lib/site-packages/httpx-0.28.1.dist-info/licenses/LICENSE.md
./.venv-win/Lib/site-packages/httpx/__init__.py
./.venv-win/Lib/site-packages/httpx/__version__.py
./.venv-win/Lib/site-packages/httpx/_api.py
./.venv-win/Lib/site-packages/httpx/_auth.py
./.venv-win/Lib/site-packages/httpx/_client.py
./.venv-win/Lib/site-packages/httpx/_config.py
./.venv-win/Lib/site-packages/httpx/_content.py
./.venv-win/Lib/site-packages/httpx/_decoders.py
./.venv-win/Lib/site-packages/httpx/_exceptions.py
./.venv-win/Lib/site-packages/httpx/_main.py
./.venv-win/Lib/site-packages/httpx/_models.py
./.venv-win/Lib/site-packages/httpx/_multipart.py
./.venv-win/Lib/site-packages/httpx/_status_codes.py
./.venv-win/Lib/site-packages/httpx/_transports/__init__.py
./.venv-win/Lib/site-packages/httpx/_transports/asgi.py
./.venv-win/Lib/site-packages/httpx/_transports/base.py
./.venv-win/Lib/site-packages/httpx/_transports/default.py
./.venv-win/Lib/site-packages/httpx/_transports/mock.py
./.venv-win/Lib/site-packages/httpx/_transports/wsgi.py
./.venv-win/Lib/site-packages/httpx/_types.py
./.venv-win/Lib/site-packages/httpx/_urlparse.py
./.venv-win/Lib/site-packages/httpx/_urls.py
./.venv-win/Lib/site-packages/httpx/_utils.py
./.venv-win/Lib/site-packages/httpx/py.typed
./.venv-win/Lib/site-packages/idna-3.20.dist-info/INSTALLER
./.venv-win/Lib/site-packages/idna-3.20.dist-info/METADATA
./.venv-win/Lib/site-packages/idna-3.20.dist-info/RECORD
./.venv-win/Lib/site-packages/idna-3.20.dist-info/REQUESTED
./.venv-win/Lib/site-packages/idna-3.20.dist-info/WHEEL
./.venv-win/Lib/site-packages/idna-3.20.dist-info/entry_points.txt
./.venv-win/Lib/site-packages/idna-3.20.dist-info/licenses/LICENSE.md
./.venv-win/Lib/site-packages/idna/__init__.py
./.venv-win/Lib/site-packages/idna/__main__.py
./.venv-win/Lib/site-packages/idna/cli.py
./.venv-win/Lib/site-packages/idna/codec.py
./.venv-win/Lib/site-packages/idna/compat.py
./.venv-win/Lib/site-packages/idna/core.py
./.venv-win/Lib/site-packages/idna/idnadata.py
./.venv-win/Lib/site-packages/idna/intranges.py
./.venv-win/Lib/site-packages/idna/package_data.py
./.venv-win/Lib/site-packages/idna/py.typed
./.venv-win/Lib/site-packages/idna/uts46data.py
./.venv-win/Lib/site-packages/iniconfig-2.3.1.dist-info/INSTALLER
./.venv-win/Lib/site-packages/iniconfig-2.3.1.dist-info/METADATA
./.venv-win/Lib/site-packages/iniconfig-2.3.1.dist-info/RECORD
./.venv-win/Lib/site-packages/iniconfig-2.3.1.dist-info/REQUESTED
./.venv-win/Lib/site-packages/iniconfig-2.3.1.dist-info/WHEEL
./.venv-win/Lib/site-packages/iniconfig-2.3.1.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/iniconfig-2.3.1.dist-info/top_level.txt
./.venv-win/Lib/site-packages/iniconfig/__init__.py
./.venv-win/Lib/site-packages/iniconfig/_parse.py
./.venv-win/Lib/site-packages/iniconfig/_version.py
./.venv-win/Lib/site-packages/iniconfig/exceptions.py
./.venv-win/Lib/site-packages/iniconfig/py.typed
./.venv-win/Lib/site-packages/markdown_it/__init__.py
./.venv-win/Lib/site-packages/markdown_it/_compat.py
./.venv-win/Lib/site-packages/markdown_it/_punycode.py
./.venv-win/Lib/site-packages/markdown_it/cli/__init__.py
./.venv-win/Lib/site-packages/markdown_it/cli/parse.py
./.venv-win/Lib/site-packages/markdown_it/common/__init__.py
./.venv-win/Lib/site-packages/markdown_it/common/entities.py
./.venv-win/Lib/site-packages/markdown_it/common/html_blocks.py
./.venv-win/Lib/site-packages/markdown_it/common/html_re.py
./.venv-win/Lib/site-packages/markdown_it/common/normalize_url.py
./.venv-win/Lib/site-packages/markdown_it/common/utils.py
./.venv-win/Lib/site-packages/markdown_it/helpers/__init__.py
./.venv-win/Lib/site-packages/markdown_it/helpers/parse_link_destination.py
./.venv-win/Lib/site-packages/markdown_it/helpers/parse_link_label.py
./.venv-win/Lib/site-packages/markdown_it/helpers/parse_link_title.py
./.venv-win/Lib/site-packages/markdown_it/main.py
./.venv-win/Lib/site-packages/markdown_it/parser_block.py
./.venv-win/Lib/site-packages/markdown_it/parser_core.py
./.venv-win/Lib/site-packages/markdown_it/parser_inline.py
./.venv-win/Lib/site-packages/markdown_it/port.yaml
./.venv-win/Lib/site-packages/markdown_it/presets/__init__.py
./.venv-win/Lib/site-packages/markdown_it/presets/commonmark.py
./.venv-win/Lib/site-packages/markdown_it/presets/default.py
./.venv-win/Lib/site-packages/markdown_it/presets/zero.py
./.venv-win/Lib/site-packages/markdown_it/py.typed
./.venv-win/Lib/site-packages/markdown_it/renderer.py
./.venv-win/Lib/site-packages/markdown_it/ruler.py
./.venv-win/Lib/site-packages/markdown_it/rules_block/__init__.py
./.venv-win/Lib/site-packages/markdown_it/rules_block/blockquote.py
./.venv-win/Lib/site-packages/markdown_it/rules_block/code.py
./.venv-win/Lib/site-packages/markdown_it/rules_block/fence.py
./.venv-win/Lib/site-packages/markdown_it/rules_block/heading.py
./.venv-win/Lib/site-packages/markdown_it/rules_block/hr.py
./.venv-win/Lib/site-packages/markdown_it/rules_block/html_block.py
./.venv-win/Lib/site-packages/markdown_it/rules_block/lheading.py
./.venv-win/Lib/site-packages/markdown_it/rules_block/list.py
./.venv-win/Lib/site-packages/markdown_it/rules_block/paragraph.py
./.venv-win/Lib/site-packages/markdown_it/rules_block/reference.py
./.venv-win/Lib/site-packages/markdown_it/rules_block/state_block.py
./.venv-win/Lib/site-packages/markdown_it/rules_block/table.py
./.venv-win/Lib/site-packages/markdown_it/rules_core/__init__.py
./.venv-win/Lib/site-packages/markdown_it/rules_core/block.py
./.venv-win/Lib/site-packages/markdown_it/rules_core/inline.py
./.venv-win/Lib/site-packages/markdown_it/rules_core/linkify.py
./.venv-win/Lib/site-packages/markdown_it/rules_core/normalize.py
./.venv-win/Lib/site-packages/markdown_it/rules_core/replacements.py
./.venv-win/Lib/site-packages/markdown_it/rules_core/smartquotes.py
./.venv-win/Lib/site-packages/markdown_it/rules_core/state_core.py
./.venv-win/Lib/site-packages/markdown_it/rules_core/text_join.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/__init__.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/autolink.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/backticks.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/balance_pairs.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/emphasis.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/entity.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/escape.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/fragments_join.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/html_inline.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/image.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/link.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/linkify.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/newline.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/state_inline.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/strikethrough.py
./.venv-win/Lib/site-packages/markdown_it/rules_inline/text.py
./.venv-win/Lib/site-packages/markdown_it/token.py
./.venv-win/Lib/site-packages/markdown_it/tree.py
./.venv-win/Lib/site-packages/markdown_it/utils.py
./.venv-win/Lib/site-packages/markdown_it_py-4.3.0.dist-info/INSTALLER
./.venv-win/Lib/site-packages/markdown_it_py-4.3.0.dist-info/METADATA
./.venv-win/Lib/site-packages/markdown_it_py-4.3.0.dist-info/RECORD
./.venv-win/Lib/site-packages/markdown_it_py-4.3.0.dist-info/REQUESTED
./.venv-win/Lib/site-packages/markdown_it_py-4.3.0.dist-info/WHEEL
./.venv-win/Lib/site-packages/markdown_it_py-4.3.0.dist-info/entry_points.txt
./.venv-win/Lib/site-packages/markdown_it_py-4.3.0.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/markdown_it_py-4.3.0.dist-info/licenses/LICENSE.markdown-it
./.venv-win/Lib/site-packages/mdurl-0.1.2.dist-info/INSTALLER
./.venv-win/Lib/site-packages/mdurl-0.1.2.dist-info/LICENSE
./.venv-win/Lib/site-packages/mdurl-0.1.2.dist-info/METADATA
./.venv-win/Lib/site-packages/mdurl-0.1.2.dist-info/RECORD
./.venv-win/Lib/site-packages/mdurl-0.1.2.dist-info/REQUESTED
./.venv-win/Lib/site-packages/mdurl-0.1.2.dist-info/WHEEL
./.venv-win/Lib/site-packages/mdurl/__init__.py
./.venv-win/Lib/site-packages/mdurl/_decode.py
./.venv-win/Lib/site-packages/mdurl/_encode.py
./.venv-win/Lib/site-packages/mdurl/_format.py
./.venv-win/Lib/site-packages/mdurl/_parse.py
./.venv-win/Lib/site-packages/mdurl/_url.py
./.venv-win/Lib/site-packages/mdurl/py.typed
./.venv-win/Lib/site-packages/opentelemetry/_logs/__init__.py
./.venv-win/Lib/site-packages/opentelemetry/_logs/_internal/__init__.py
./.venv-win/Lib/site-packages/opentelemetry/_logs/py.typed
./.venv-win/Lib/site-packages/opentelemetry/_logs/severity/__init__.py
./.venv-win/Lib/site-packages/opentelemetry/attributes/__init__.py
./.venv-win/Lib/site-packages/opentelemetry/attributes/py.typed
./.venv-win/Lib/site-packages/opentelemetry/baggage/__init__.py
./.venv-win/Lib/site-packages/opentelemetry/baggage/propagation/__init__.py
./.venv-win/Lib/site-packages/opentelemetry/baggage/py.typed
./.venv-win/Lib/site-packages/opentelemetry/context/__init__.py
./.venv-win/Lib/site-packages/opentelemetry/context/context.py
./.venv-win/Lib/site-packages/opentelemetry/context/contextvars_context.py
./.venv-win/Lib/site-packages/opentelemetry/context/py.typed
./.venv-win/Lib/site-packages/opentelemetry/environment_variables/__init__.py
./.venv-win/Lib/site-packages/opentelemetry/environment_variables/py.typed
./.venv-win/Lib/site-packages/opentelemetry/metrics/__init__.py
./.venv-win/Lib/site-packages/opentelemetry/metrics/_internal/__init__.py
./.venv-win/Lib/site-packages/opentelemetry/metrics/_internal/instrument.py
./.venv-win/Lib/site-packages/opentelemetry/metrics/_internal/observation.py
./.venv-win/Lib/site-packages/opentelemetry/metrics/py.typed
./.venv-win/Lib/site-packages/opentelemetry/propagate/__init__.py
./.venv-win/Lib/site-packages/opentelemetry/propagate/py.typed
./.venv-win/Lib/site-packages/opentelemetry/propagators/_envcarrier.py
./.venv-win/Lib/site-packages/opentelemetry/propagators/composite.py
./.venv-win/Lib/site-packages/opentelemetry/propagators/py.typed
./.venv-win/Lib/site-packages/opentelemetry/propagators/textmap.py
./.venv-win/Lib/site-packages/opentelemetry/py.typed
./.venv-win/Lib/site-packages/opentelemetry/trace/__init__.py
./.venv-win/Lib/site-packages/opentelemetry/trace/propagation/__init__.py
./.venv-win/Lib/site-packages/opentelemetry/trace/propagation/tracecontext.py
./.venv-win/Lib/site-packages/opentelemetry/trace/py.typed
./.venv-win/Lib/site-packages/opentelemetry/trace/span.py
./.venv-win/Lib/site-packages/opentelemetry/trace/status.py
./.venv-win/Lib/site-packages/opentelemetry/util/_decorator.py
./.venv-win/Lib/site-packages/opentelemetry/util/_importlib_metadata.py
./.venv-win/Lib/site-packages/opentelemetry/util/_once.py
./.venv-win/Lib/site-packages/opentelemetry/util/_providers.py
./.venv-win/Lib/site-packages/opentelemetry/util/py.typed
./.venv-win/Lib/site-packages/opentelemetry/util/re.py
./.venv-win/Lib/site-packages/opentelemetry/util/types.py
./.venv-win/Lib/site-packages/opentelemetry/version/__init__.py
./.venv-win/Lib/site-packages/opentelemetry/version/py.typed
./.venv-win/Lib/site-packages/opentelemetry_api-1.45.2.dist-info/INSTALLER
./.venv-win/Lib/site-packages/opentelemetry_api-1.45.2.dist-info/METADATA
./.venv-win/Lib/site-packages/opentelemetry_api-1.45.2.dist-info/RECORD
./.venv-win/Lib/site-packages/opentelemetry_api-1.45.2.dist-info/REQUESTED
./.venv-win/Lib/site-packages/opentelemetry_api-1.45.2.dist-info/WHEEL
./.venv-win/Lib/site-packages/opentelemetry_api-1.45.2.dist-info/entry_points.txt
./.venv-win/Lib/site-packages/opentelemetry_api-1.45.2.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/packaging-26.4.dist-info/INSTALLER
./.venv-win/Lib/site-packages/packaging-26.4.dist-info/METADATA
./.venv-win/Lib/site-packages/packaging-26.4.dist-info/RECORD
./.venv-win/Lib/site-packages/packaging-26.4.dist-info/REQUESTED
./.venv-win/Lib/site-packages/packaging-26.4.dist-info/WHEEL
./.venv-win/Lib/site-packages/packaging-26.4.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/packaging-26.4.dist-info/licenses/LICENSE.APACHE
./.venv-win/Lib/site-packages/packaging-26.4.dist-info/licenses/LICENSE.BSD
./.venv-win/Lib/site-packages/packaging/__init__.py
./.venv-win/Lib/site-packages/packaging/_elffile.py
./.venv-win/Lib/site-packages/packaging/_manylinux.py
./.venv-win/Lib/site-packages/packaging/_musllinux.py
./.venv-win/Lib/site-packages/packaging/_parser.py
./.venv-win/Lib/site-packages/packaging/_ranges.py
./.venv-win/Lib/site-packages/packaging/_structures.py
./.venv-win/Lib/site-packages/packaging/_tokenizer.py
./.venv-win/Lib/site-packages/packaging/dependency_groups.py
./.venv-win/Lib/site-packages/packaging/direct_url.py
./.venv-win/Lib/site-packages/packaging/errors.py
./.venv-win/Lib/site-packages/packaging/licenses/__init__.py
./.venv-win/Lib/site-packages/packaging/licenses/_spdx.py
./.venv-win/Lib/site-packages/packaging/markers.py
./.venv-win/Lib/site-packages/packaging/metadata.py
./.venv-win/Lib/site-packages/packaging/py.typed
./.venv-win/Lib/site-packages/packaging/pylock.py
./.venv-win/Lib/site-packages/packaging/ranges.py
./.venv-win/Lib/site-packages/packaging/requirements.py
./.venv-win/Lib/site-packages/packaging/specifiers.py
./.venv-win/Lib/site-packages/packaging/tags.py
./.venv-win/Lib/site-packages/packaging/utils.py
./.venv-win/Lib/site-packages/packaging/version.py
./.venv-win/Lib/site-packages/pluggy-1.7.0.dist-info/INSTALLER
./.venv-win/Lib/site-packages/pluggy-1.7.0.dist-info/METADATA
./.venv-win/Lib/site-packages/pluggy-1.7.0.dist-info/RECORD
./.venv-win/Lib/site-packages/pluggy-1.7.0.dist-info/REQUESTED
./.venv-win/Lib/site-packages/pluggy-1.7.0.dist-info/WHEEL
./.venv-win/Lib/site-packages/pluggy-1.7.0.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/pluggy-1.7.0.dist-info/top_level.txt
./.venv-win/Lib/site-packages/pluggy/__init__.py
./.venv-win/Lib/site-packages/pluggy/_caller.py
./.venv-win/Lib/site-packages/pluggy/_callers.py
./.venv-win/Lib/site-packages/pluggy/_compat.py
./.venv-win/Lib/site-packages/pluggy/_config.py
./.venv-win/Lib/site-packages/pluggy/_decorators.py
./.venv-win/Lib/site-packages/pluggy/_execution.py
./.venv-win/Lib/site-packages/pluggy/_hooks.py
./.venv-win/Lib/site-packages/pluggy/_impl.py
./.venv-win/Lib/site-packages/pluggy/_manager.py
./.venv-win/Lib/site-packages/pluggy/_result.py
./.venv-win/Lib/site-packages/pluggy/_tracing.py
./.venv-win/Lib/site-packages/pluggy/_warnings.py
./.venv-win/Lib/site-packages/pluggy/py.typed
./.venv-win/Lib/site-packages/py.py
./.venv-win/Lib/site-packages/pydantic-2.14.4.dist-info/INSTALLER
./.venv-win/Lib/site-packages/pydantic-2.14.4.dist-info/METADATA
./.venv-win/Lib/site-packages/pydantic-2.14.4.dist-info/RECORD
./.venv-win/Lib/site-packages/pydantic-2.14.4.dist-info/REQUESTED
./.venv-win/Lib/site-packages/pydantic-2.14.4.dist-info/WHEEL
./.venv-win/Lib/site-packages/pydantic-2.14.4.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/pydantic/__init__.py
./.venv-win/Lib/site-packages/pydantic/_internal/__init__.py
./.venv-win/Lib/site-packages/pydantic/_internal/_config.py
./.venv-win/Lib/site-packages/pydantic/_internal/_contextlib.py
./.venv-win/Lib/site-packages/pydantic/_internal/_core_metadata.py
./.venv-win/Lib/site-packages/pydantic/_internal/_core_utils.py
./.venv-win/Lib/site-packages/pydantic/_internal/_dataclasses.py
./.venv-win/Lib/site-packages/pydantic/_internal/_decorators.py
./.venv-win/Lib/site-packages/pydantic/_internal/_decorators_v1.py
./.venv-win/Lib/site-packages/pydantic/_internal/_discriminated_union.py
./.venv-win/Lib/site-packages/pydantic/_internal/_docs_extraction.py
./.venv-win/Lib/site-packages/pydantic/_internal/_fields.py
./.venv-win/Lib/site-packages/pydantic/_internal/_forward_ref.py
./.venv-win/Lib/site-packages/pydantic/_internal/_generate_schema.py
./.venv-win/Lib/site-packages/pydantic/_internal/_generics.py
./.venv-win/Lib/site-packages/pydantic/_internal/_git.py
./.venv-win/Lib/site-packages/pydantic/_internal/_import_utils.py
./.venv-win/Lib/site-packages/pydantic/_internal/_known_annotated_metadata.py
./.venv-win/Lib/site-packages/pydantic/_internal/_mock_val_ser.py
./.venv-win/Lib/site-packages/pydantic/_internal/_model_construction.py
./.venv-win/Lib/site-packages/pydantic/_internal/_namespace_utils.py
./.venv-win/Lib/site-packages/pydantic/_internal/_repr.py
./.venv-win/Lib/site-packages/pydantic/_internal/_schema_gather.py
./.venv-win/Lib/site-packages/pydantic/_internal/_schema_generation_shared.py
./.venv-win/Lib/site-packages/pydantic/_internal/_serializers.py
./.venv-win/Lib/site-packages/pydantic/_internal/_signature.py
./.venv-win/Lib/site-packages/pydantic/_internal/_type_refs.py
./.venv-win/Lib/site-packages/pydantic/_internal/_typing_extra.py
./.venv-win/Lib/site-packages/pydantic/_internal/_utils.py
./.venv-win/Lib/site-packages/pydantic/_internal/_validate_call.py
./.venv-win/Lib/site-packages/pydantic/_internal/_validators.py
./.venv-win/Lib/site-packages/pydantic/_migration.py
./.venv-win/Lib/site-packages/pydantic/alias_generators.py
./.venv-win/Lib/site-packages/pydantic/aliases.py
./.venv-win/Lib/site-packages/pydantic/annotated_handlers.py
./.venv-win/Lib/site-packages/pydantic/class_validators.py
./.venv-win/Lib/site-packages/pydantic/color.py
./.venv-win/Lib/site-packages/pydantic/config.py
./.venv-win/Lib/site-packages/pydantic/dataclasses.py
./.venv-win/Lib/site-packages/pydantic/datetime_parse.py
./.venv-win/Lib/site-packages/pydantic/decorator.py
./.venv-win/Lib/site-packages/pydantic/deprecated/__init__.py
./.venv-win/Lib/site-packages/pydantic/deprecated/class_validators.py
./.venv-win/Lib/site-packages/pydantic/deprecated/config.py
./.venv-win/Lib/site-packages/pydantic/deprecated/copy_internals.py
./.venv-win/Lib/site-packages/pydantic/deprecated/decorator.py
./.venv-win/Lib/site-packages/pydantic/deprecated/json.py
./.venv-win/Lib/site-packages/pydantic/deprecated/parse.py
./.venv-win/Lib/site-packages/pydantic/deprecated/tools.py
./.venv-win/Lib/site-packages/pydantic/env_settings.py
./.venv-win/Lib/site-packages/pydantic/error_wrappers.py
./.venv-win/Lib/site-packages/pydantic/errors.py
./.venv-win/Lib/site-packages/pydantic/experimental/__init__.py
./.venv-win/Lib/site-packages/pydantic/experimental/arguments_schema.py
./.venv-win/Lib/site-packages/pydantic/experimental/missing_sentinel.py
./.venv-win/Lib/site-packages/pydantic/experimental/pipeline.py
./.venv-win/Lib/site-packages/pydantic/fields.py
./.venv-win/Lib/site-packages/pydantic/functional_serializers.py
./.venv-win/Lib/site-packages/pydantic/functional_validators.py
./.venv-win/Lib/site-packages/pydantic/generics.py
./.venv-win/Lib/site-packages/pydantic/json.py
./.venv-win/Lib/site-packages/pydantic/json_schema.py
./.venv-win/Lib/site-packages/pydantic/main.py
./.venv-win/Lib/site-packages/pydantic/mypy.py
./.venv-win/Lib/site-packages/pydantic/networks.py
./.venv-win/Lib/site-packages/pydantic/parse.py
./.venv-win/Lib/site-packages/pydantic/plugin/__init__.py
./.venv-win/Lib/site-packages/pydantic/plugin/_loader.py
./.venv-win/Lib/site-packages/pydantic/plugin/_schema_validator.py
./.venv-win/Lib/site-packages/pydantic/py.typed
./.venv-win/Lib/site-packages/pydantic/root_model.py
./.venv-win/Lib/site-packages/pydantic/schema.py
./.venv-win/Lib/site-packages/pydantic/tools.py
./.venv-win/Lib/site-packages/pydantic/type_adapter.py
./.venv-win/Lib/site-packages/pydantic/types.py
./.venv-win/Lib/site-packages/pydantic/typing.py
./.venv-win/Lib/site-packages/pydantic/utils.py
./.venv-win/Lib/site-packages/pydantic/v1/__init__.py
./.venv-win/Lib/site-packages/pydantic/v1/_hypothesis_plugin.py
./.venv-win/Lib/site-packages/pydantic/v1/annotated_types.py
./.venv-win/Lib/site-packages/pydantic/v1/class_validators.py
./.venv-win/Lib/site-packages/pydantic/v1/color.py
./.venv-win/Lib/site-packages/pydantic/v1/config.py
./.venv-win/Lib/site-packages/pydantic/v1/dataclasses.py
./.venv-win/Lib/site-packages/pydantic/v1/datetime_parse.py
./.venv-win/Lib/site-packages/pydantic/v1/decorator.py
./.venv-win/Lib/site-packages/pydantic/v1/env_settings.py
./.venv-win/Lib/site-packages/pydantic/v1/error_wrappers.py
./.venv-win/Lib/site-packages/pydantic/v1/errors.py
./.venv-win/Lib/site-packages/pydantic/v1/fields.py
./.venv-win/Lib/site-packages/pydantic/v1/generics.py
./.venv-win/Lib/site-packages/pydantic/v1/json.py
./.venv-win/Lib/site-packages/pydantic/v1/main.py
./.venv-win/Lib/site-packages/pydantic/v1/mypy.py
./.venv-win/Lib/site-packages/pydantic/v1/networks.py
./.venv-win/Lib/site-packages/pydantic/v1/parse.py
./.venv-win/Lib/site-packages/pydantic/v1/py.typed
./.venv-win/Lib/site-packages/pydantic/v1/schema.py
./.venv-win/Lib/site-packages/pydantic/v1/tools.py
./.venv-win/Lib/site-packages/pydantic/v1/types.py
./.venv-win/Lib/site-packages/pydantic/v1/typing.py
./.venv-win/Lib/site-packages/pydantic/v1/utils.py
./.venv-win/Lib/site-packages/pydantic/v1/validators.py
./.venv-win/Lib/site-packages/pydantic/v1/version.py
./.venv-win/Lib/site-packages/pydantic/validate_call_decorator.py
./.venv-win/Lib/site-packages/pydantic/validators.py
./.venv-win/Lib/site-packages/pydantic/version.py
./.venv-win/Lib/site-packages/pydantic/warnings.py
./.venv-win/Lib/site-packages/pydantic_core-2.50.5.dist-info/INSTALLER
./.venv-win/Lib/site-packages/pydantic_core-2.50.5.dist-info/METADATA
./.venv-win/Lib/site-packages/pydantic_core-2.50.5.dist-info/RECORD
./.venv-win/Lib/site-packages/pydantic_core-2.50.5.dist-info/REQUESTED
./.venv-win/Lib/site-packages/pydantic_core-2.50.5.dist-info/WHEEL
./.venv-win/Lib/site-packages/pydantic_core-2.50.5.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/pydantic_core-2.50.5.dist-info/sboms/pydantic-core.cyclonedx.json
./.venv-win/Lib/site-packages/pydantic_core/__init__.py
./.venv-win/Lib/site-packages/pydantic_core/_pydantic_core.cp315-win_amd64.pyd
./.venv-win/Lib/site-packages/pydantic_core/_pydantic_core/__init__.pyi
./.venv-win/Lib/site-packages/pydantic_core/_pydantic_core/_schema_gather.pyi
./.venv-win/Lib/site-packages/pydantic_core/core_schema.py
./.venv-win/Lib/site-packages/pydantic_core/py.typed
./.venv-win/Lib/site-packages/pygments-2.21.0.dist-info/INSTALLER
./.venv-win/Lib/site-packages/pygments-2.21.0.dist-info/METADATA
./.venv-win/Lib/site-packages/pygments-2.21.0.dist-info/RECORD
./.venv-win/Lib/site-packages/pygments-2.21.0.dist-info/REQUESTED
./.venv-win/Lib/site-packages/pygments-2.21.0.dist-info/WHEEL
./.venv-win/Lib/site-packages/pygments-2.21.0.dist-info/entry_points.txt
./.venv-win/Lib/site-packages/pygments-2.21.0.dist-info/licenses/AUTHORS
./.venv-win/Lib/site-packages/pygments-2.21.0.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/pygments/__init__.py
./.venv-win/Lib/site-packages/pygments/__main__.py
./.venv-win/Lib/site-packages/pygments/cmdline.py
./.venv-win/Lib/site-packages/pygments/console.py
./.venv-win/Lib/site-packages/pygments/filter.py
./.venv-win/Lib/site-packages/pygments/filters/__init__.py
./.venv-win/Lib/site-packages/pygments/formatter.py
./.venv-win/Lib/site-packages/pygments/formatters/__init__.py
./.venv-win/Lib/site-packages/pygments/formatters/_mapping.py
./.venv-win/Lib/site-packages/pygments/formatters/bbcode.py
./.venv-win/Lib/site-packages/pygments/formatters/groff.py
./.venv-win/Lib/site-packages/pygments/formatters/html.py
./.venv-win/Lib/site-packages/pygments/formatters/img.py
./.venv-win/Lib/site-packages/pygments/formatters/irc.py
./.venv-win/Lib/site-packages/pygments/formatters/latex.py
./.venv-win/Lib/site-packages/pygments/formatters/other.py
./.venv-win/Lib/site-packages/pygments/formatters/pangomarkup.py
./.venv-win/Lib/site-packages/pygments/formatters/rtf.py
./.venv-win/Lib/site-packages/pygments/formatters/svg.py
./.venv-win/Lib/site-packages/pygments/formatters/terminal.py
./.venv-win/Lib/site-packages/pygments/formatters/terminal256.py
./.venv-win/Lib/site-packages/pygments/lexer.py
./.venv-win/Lib/site-packages/pygments/lexers/__init__.py
./.venv-win/Lib/site-packages/pygments/lexers/_ada_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_asy_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_cl_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_cocoa_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_csound_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_css_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_googlesql_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_julia_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_lasso_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_lilypond_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_lua_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_luau_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_mapping.py
./.venv-win/Lib/site-packages/pygments/lexers/_mql_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_mysql_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_openedge_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_php_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_postgres_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_qlik_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_scheme_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_scilab_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_sourcemod_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_sql_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_stan_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_stata_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_tsql_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_usd_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_vbscript_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/_vim_builtins.py
./.venv-win/Lib/site-packages/pygments/lexers/actionscript.py
./.venv-win/Lib/site-packages/pygments/lexers/ada.py
./.venv-win/Lib/site-packages/pygments/lexers/agile.py
./.venv-win/Lib/site-packages/pygments/lexers/algebra.py
./.venv-win/Lib/site-packages/pygments/lexers/ambient.py
./.venv-win/Lib/site-packages/pygments/lexers/amdgpu.py
./.venv-win/Lib/site-packages/pygments/lexers/ampl.py
./.venv-win/Lib/site-packages/pygments/lexers/apdlexer.py
./.venv-win/Lib/site-packages/pygments/lexers/apl.py
./.venv-win/Lib/site-packages/pygments/lexers/archetype.py
./.venv-win/Lib/site-packages/pygments/lexers/arrow.py
./.venv-win/Lib/site-packages/pygments/lexers/arturo.py
./.venv-win/Lib/site-packages/pygments/lexers/asc.py
./.venv-win/Lib/site-packages/pygments/lexers/asm.py
./.venv-win/Lib/site-packages/pygments/lexers/asn1.py
./.venv-win/Lib/site-packages/pygments/lexers/automation.py
./.venv-win/Lib/site-packages/pygments/lexers/bare.py
./.venv-win/Lib/site-packages/pygments/lexers/basic.py
./.venv-win/Lib/site-packages/pygments/lexers/bdd.py
./.venv-win/Lib/site-packages/pygments/lexers/berry.py
./.venv-win/Lib/site-packages/pygments/lexers/bibtex.py
./.venv-win/Lib/site-packages/pygments/lexers/bitbake.py
./.venv-win/Lib/site-packages/pygments/lexers/blueprint.py
./.venv-win/Lib/site-packages/pygments/lexers/boa.py
./.venv-win/Lib/site-packages/pygments/lexers/bqn.py
./.venv-win/Lib/site-packages/pygments/lexers/business.py
./.venv-win/Lib/site-packages/pygments/lexers/c_cpp.py
./.venv-win/Lib/site-packages/pygments/lexers/c_like.py
./.venv-win/Lib/site-packages/pygments/lexers/capnproto.py
./.venv-win/Lib/site-packages/pygments/lexers/carbon.py
./.venv-win/Lib/site-packages/pygments/lexers/cddl.py
./.venv-win/Lib/site-packages/pygments/lexers/cel.py
./.venv-win/Lib/site-packages/pygments/lexers/chapel.py
./.venv-win/Lib/site-packages/pygments/lexers/clean.py
./.venv-win/Lib/site-packages/pygments/lexers/codeql.py
./.venv-win/Lib/site-packages/pygments/lexers/comal.py
./.venv-win/Lib/site-packages/pygments/lexers/compiled.py
./.venv-win/Lib/site-packages/pygments/lexers/configs.py
./.venv-win/Lib/site-packages/pygments/lexers/console.py
./.venv-win/Lib/site-packages/pygments/lexers/cplint.py
./.venv-win/Lib/site-packages/pygments/lexers/crystal.py
./.venv-win/Lib/site-packages/pygments/lexers/csound.py
./.venv-win/Lib/site-packages/pygments/lexers/css.py
./.venv-win/Lib/site-packages/pygments/lexers/d.py
./.venv-win/Lib/site-packages/pygments/lexers/dalvik.py
./.venv-win/Lib/site-packages/pygments/lexers/data.py
./.venv-win/Lib/site-packages/pygments/lexers/dax.py
./.venv-win/Lib/site-packages/pygments/lexers/devicetree.py
./.venv-win/Lib/site-packages/pygments/lexers/diff.py
./.venv-win/Lib/site-packages/pygments/lexers/dns.py
./.venv-win/Lib/site-packages/pygments/lexers/dotnet.py
./.venv-win/Lib/site-packages/pygments/lexers/dsls.py
./.venv-win/Lib/site-packages/pygments/lexers/dylan.py
./.venv-win/Lib/site-packages/pygments/lexers/ecl.py
./.venv-win/Lib/site-packages/pygments/lexers/eiffel.py
./.venv-win/Lib/site-packages/pygments/lexers/elm.py
./.venv-win/Lib/site-packages/pygments/lexers/elpi.py
./.venv-win/Lib/site-packages/pygments/lexers/email.py
./.venv-win/Lib/site-packages/pygments/lexers/erlang.py
./.venv-win/Lib/site-packages/pygments/lexers/esoteric.py
./.venv-win/Lib/site-packages/pygments/lexers/ezhil.py
./.venv-win/Lib/site-packages/pygments/lexers/factor.py
./.venv-win/Lib/site-packages/pygments/lexers/fantom.py
./.venv-win/Lib/site-packages/pygments/lexers/felix.py
./.venv-win/Lib/site-packages/pygments/lexers/fift.py
./.venv-win/Lib/site-packages/pygments/lexers/floscript.py
./.venv-win/Lib/site-packages/pygments/lexers/forth.py
./.venv-win/Lib/site-packages/pygments/lexers/fortran.py
./.venv-win/Lib/site-packages/pygments/lexers/foxpro.py
./.venv-win/Lib/site-packages/pygments/lexers/freefem.py
./.venv-win/Lib/site-packages/pygments/lexers/func.py
./.venv-win/Lib/site-packages/pygments/lexers/functional.py
./.venv-win/Lib/site-packages/pygments/lexers/futhark.py
./.venv-win/Lib/site-packages/pygments/lexers/gcodelexer.py
./.venv-win/Lib/site-packages/pygments/lexers/gdscript.py
./.venv-win/Lib/site-packages/pygments/lexers/gleam.py
./.venv-win/Lib/site-packages/pygments/lexers/go.py
./.venv-win/Lib/site-packages/pygments/lexers/grammar_notation.py
./.venv-win/Lib/site-packages/pygments/lexers/graph.py
./.venv-win/Lib/site-packages/pygments/lexers/graphics.py
./.venv-win/Lib/site-packages/pygments/lexers/graphql.py
./.venv-win/Lib/site-packages/pygments/lexers/graphviz.py
./.venv-win/Lib/site-packages/pygments/lexers/gsql.py
./.venv-win/Lib/site-packages/pygments/lexers/hare.py
./.venv-win/Lib/site-packages/pygments/lexers/haskell.py
./.venv-win/Lib/site-packages/pygments/lexers/haxe.py
./.venv-win/Lib/site-packages/pygments/lexers/hdl.py
./.venv-win/Lib/site-packages/pygments/lexers/hexdump.py
./.venv-win/Lib/site-packages/pygments/lexers/html.py
./.venv-win/Lib/site-packages/pygments/lexers/idl.py
./.venv-win/Lib/site-packages/pygments/lexers/igor.py
./.venv-win/Lib/site-packages/pygments/lexers/inferno.py
./.venv-win/Lib/site-packages/pygments/lexers/installers.py
./.venv-win/Lib/site-packages/pygments/lexers/int_fiction.py
./.venv-win/Lib/site-packages/pygments/lexers/iolang.py
./.venv-win/Lib/site-packages/pygments/lexers/j.py
./.venv-win/Lib/site-packages/pygments/lexers/javascript.py
./.venv-win/Lib/site-packages/pygments/lexers/jmespath.py
./.venv-win/Lib/site-packages/pygments/lexers/jslt.py
./.venv-win/Lib/site-packages/pygments/lexers/json5.py
./.venv-win/Lib/site-packages/pygments/lexers/jsonnet.py
./.venv-win/Lib/site-packages/pygments/lexers/jsx.py
./.venv-win/Lib/site-packages/pygments/lexers/julia.py
./.venv-win/Lib/site-packages/pygments/lexers/jvm.py
./.venv-win/Lib/site-packages/pygments/lexers/kuin.py
./.venv-win/Lib/site-packages/pygments/lexers/kusto.py
./.venv-win/Lib/site-packages/pygments/lexers/ldap.py
./.venv-win/Lib/site-packages/pygments/lexers/lean.py
./.venv-win/Lib/site-packages/pygments/lexers/lilypond.py
./.venv-win/Lib/site-packages/pygments/lexers/lisp.py
./.venv-win/Lib/site-packages/pygments/lexers/macaulay2.py
./.venv-win/Lib/site-packages/pygments/lexers/make.py
./.venv-win/Lib/site-packages/pygments/lexers/maple.py
./.venv-win/Lib/site-packages/pygments/lexers/markup.py
./.venv-win/Lib/site-packages/pygments/lexers/math.py
./.venv-win/Lib/site-packages/pygments/lexers/matlab.py
./.venv-win/Lib/site-packages/pygments/lexers/maxima.py
./.venv-win/Lib/site-packages/pygments/lexers/meson.py
./.venv-win/Lib/site-packages/pygments/lexers/mime.py
./.venv-win/Lib/site-packages/pygments/lexers/minecraft.py
./.venv-win/Lib/site-packages/pygments/lexers/mips.py
./.venv-win/Lib/site-packages/pygments/lexers/ml.py
./.venv-win/Lib/site-packages/pygments/lexers/modeling.py
./.venv-win/Lib/site-packages/pygments/lexers/modula2.py
./.venv-win/Lib/site-packages/pygments/lexers/mojo.py
./.venv-win/Lib/site-packages/pygments/lexers/monte.py
./.venv-win/Lib/site-packages/pygments/lexers/mosel.py
./.venv-win/Lib/site-packages/pygments/lexers/ncl.py
./.venv-win/Lib/site-packages/pygments/lexers/nimrod.py
./.venv-win/Lib/site-packages/pygments/lexers/nit.py
./.venv-win/Lib/site-packages/pygments/lexers/nix.py
./.venv-win/Lib/site-packages/pygments/lexers/numbair.py
./.venv-win/Lib/site-packages/pygments/lexers/oberon.py
./.venv-win/Lib/site-packages/pygments/lexers/objective.py
./.venv-win/Lib/site-packages/pygments/lexers/ooc.py
./.venv-win/Lib/site-packages/pygments/lexers/openscad.py
./.venv-win/Lib/site-packages/pygments/lexers/other.py
./.venv-win/Lib/site-packages/pygments/lexers/parasail.py
./.venv-win/Lib/site-packages/pygments/lexers/parsers.py
./.venv-win/Lib/site-packages/pygments/lexers/pascal.py
./.venv-win/Lib/site-packages/pygments/lexers/pawn.py
./.venv-win/Lib/site-packages/pygments/lexers/pddl.py
./.venv-win/Lib/site-packages/pygments/lexers/perl.py
./.venv-win/Lib/site-packages/pygments/lexers/phix.py
./.venv-win/Lib/site-packages/pygments/lexers/php.py
./.venv-win/Lib/site-packages/pygments/lexers/pointless.py
./.venv-win/Lib/site-packages/pygments/lexers/pony.py
./.venv-win/Lib/site-packages/pygments/lexers/praat.py
./.venv-win/Lib/site-packages/pygments/lexers/procfile.py
./.venv-win/Lib/site-packages/pygments/lexers/prolog.py
./.venv-win/Lib/site-packages/pygments/lexers/promql.py
./.venv-win/Lib/site-packages/pygments/lexers/prql.py
./.venv-win/Lib/site-packages/pygments/lexers/ptx.py
./.venv-win/Lib/site-packages/pygments/lexers/purescript.py
./.venv-win/Lib/site-packages/pygments/lexers/python.py
./.venv-win/Lib/site-packages/pygments/lexers/q.py
./.venv-win/Lib/site-packages/pygments/lexers/qlik.py
./.venv-win/Lib/site-packages/pygments/lexers/qvt.py
./.venv-win/Lib/site-packages/pygments/lexers/r.py
./.venv-win/Lib/site-packages/pygments/lexers/rdf.py
./.venv-win/Lib/site-packages/pygments/lexers/rebol.py
./.venv-win/Lib/site-packages/pygments/lexers/rego.py
./.venv-win/Lib/site-packages/pygments/lexers/rell.py
./.venv-win/Lib/site-packages/pygments/lexers/resource.py
./.venv-win/Lib/site-packages/pygments/lexers/ride.py
./.venv-win/Lib/site-packages/pygments/lexers/rita.py
./.venv-win/Lib/site-packages/pygments/lexers/rnc.py
./.venv-win/Lib/site-packages/pygments/lexers/roboconf.py
./.venv-win/Lib/site-packages/pygments/lexers/robotframework.py
./.venv-win/Lib/site-packages/pygments/lexers/ruby.py
./.venv-win/Lib/site-packages/pygments/lexers/rust.py
./.venv-win/Lib/site-packages/pygments/lexers/sas.py
./.venv-win/Lib/site-packages/pygments/lexers/savi.py
./.venv-win/Lib/site-packages/pygments/lexers/scdoc.py
./.venv-win/Lib/site-packages/pygments/lexers/scripting.py
./.venv-win/Lib/site-packages/pygments/lexers/sgf.py
./.venv-win/Lib/site-packages/pygments/lexers/shell.py
./.venv-win/Lib/site-packages/pygments/lexers/sieve.py
./.venv-win/Lib/site-packages/pygments/lexers/slash.py
./.venv-win/Lib/site-packages/pygments/lexers/smalltalk.py
./.venv-win/Lib/site-packages/pygments/lexers/smithy.py
./.venv-win/Lib/site-packages/pygments/lexers/smv.py
./.venv-win/Lib/site-packages/pygments/lexers/snobol.py
./.venv-win/Lib/site-packages/pygments/lexers/solidity.py
./.venv-win/Lib/site-packages/pygments/lexers/soong.py
./.venv-win/Lib/site-packages/pygments/lexers/sophia.py
./.venv-win/Lib/site-packages/pygments/lexers/special.py
./.venv-win/Lib/site-packages/pygments/lexers/spice.py
./.venv-win/Lib/site-packages/pygments/lexers/sql.py
./.venv-win/Lib/site-packages/pygments/lexers/srcinfo.py
./.venv-win/Lib/site-packages/pygments/lexers/stata.py
./.venv-win/Lib/site-packages/pygments/lexers/supercollider.py
./.venv-win/Lib/site-packages/pygments/lexers/tablegen.py
./.venv-win/Lib/site-packages/pygments/lexers/tact.py
./.venv-win/Lib/site-packages/pygments/lexers/tal.py
./.venv-win/Lib/site-packages/pygments/lexers/tcl.py
./.venv-win/Lib/site-packages/pygments/lexers/teal.py
./.venv-win/Lib/site-packages/pygments/lexers/templates.py
./.venv-win/Lib/site-packages/pygments/lexers/teraterm.py
./.venv-win/Lib/site-packages/pygments/lexers/testing.py
./.venv-win/Lib/site-packages/pygments/lexers/text.py
./.venv-win/Lib/site-packages/pygments/lexers/textedit.py
./.venv-win/Lib/site-packages/pygments/lexers/textfmts.py
./.venv-win/Lib/site-packages/pygments/lexers/theorem.py
./.venv-win/Lib/site-packages/pygments/lexers/thingsdb.py
./.venv-win/Lib/site-packages/pygments/lexers/tlb.py
./.venv-win/Lib/site-packages/pygments/lexers/tls.py
./.venv-win/Lib/site-packages/pygments/lexers/tnt.py
./.venv-win/Lib/site-packages/pygments/lexers/trafficscript.py
./.venv-win/Lib/site-packages/pygments/lexers/typoscript.py
./.venv-win/Lib/site-packages/pygments/lexers/typst.py
./.venv-win/Lib/site-packages/pygments/lexers/ul4.py
./.venv-win/Lib/site-packages/pygments/lexers/unicon.py
./.venv-win/Lib/site-packages/pygments/lexers/urbi.py
./.venv-win/Lib/site-packages/pygments/lexers/usd.py
./.venv-win/Lib/site-packages/pygments/lexers/varnish.py
./.venv-win/Lib/site-packages/pygments/lexers/verification.py
./.venv-win/Lib/site-packages/pygments/lexers/verifpal.py
./.venv-win/Lib/site-packages/pygments/lexers/vip.py
./.venv-win/Lib/site-packages/pygments/lexers/vyper.py
./.venv-win/Lib/site-packages/pygments/lexers/web.py
./.venv-win/Lib/site-packages/pygments/lexers/webassembly.py
./.venv-win/Lib/site-packages/pygments/lexers/webidl.py
./.venv-win/Lib/site-packages/pygments/lexers/webmisc.py
./.venv-win/Lib/site-packages/pygments/lexers/wgsl.py
./.venv-win/Lib/site-packages/pygments/lexers/whiley.py
./.venv-win/Lib/site-packages/pygments/lexers/wowtoc.py
./.venv-win/Lib/site-packages/pygments/lexers/wren.py
./.venv-win/Lib/site-packages/pygments/lexers/x10.py
./.venv-win/Lib/site-packages/pygments/lexers/xorg.py
./.venv-win/Lib/site-packages/pygments/lexers/yang.py
./.venv-win/Lib/site-packages/pygments/lexers/yara.py
./.venv-win/Lib/site-packages/pygments/lexers/zig.py
./.venv-win/Lib/site-packages/pygments/modeline.py
./.venv-win/Lib/site-packages/pygments/plugin.py
./.venv-win/Lib/site-packages/pygments/regexopt.py
./.venv-win/Lib/site-packages/pygments/scanner.py
./.venv-win/Lib/site-packages/pygments/sphinxext.py
./.venv-win/Lib/site-packages/pygments/style.py
./.venv-win/Lib/site-packages/pygments/styles/__init__.py
./.venv-win/Lib/site-packages/pygments/styles/_mapping.py
./.venv-win/Lib/site-packages/pygments/styles/abap.py
./.venv-win/Lib/site-packages/pygments/styles/algol.py
./.venv-win/Lib/site-packages/pygments/styles/algol_nu.py
./.venv-win/Lib/site-packages/pygments/styles/arduino.py
./.venv-win/Lib/site-packages/pygments/styles/autumn.py
./.venv-win/Lib/site-packages/pygments/styles/borland.py
./.venv-win/Lib/site-packages/pygments/styles/bw.py
./.venv-win/Lib/site-packages/pygments/styles/coffee.py
./.venv-win/Lib/site-packages/pygments/styles/colorful.py
./.venv-win/Lib/site-packages/pygments/styles/default.py
./.venv-win/Lib/site-packages/pygments/styles/dracula.py
./.venv-win/Lib/site-packages/pygments/styles/emacs.py
./.venv-win/Lib/site-packages/pygments/styles/friendly.py
./.venv-win/Lib/site-packages/pygments/styles/friendly_grayscale.py
./.venv-win/Lib/site-packages/pygments/styles/fruity.py
./.venv-win/Lib/site-packages/pygments/styles/gh_dark.py
./.venv-win/Lib/site-packages/pygments/styles/gruvbox.py
./.venv-win/Lib/site-packages/pygments/styles/igor.py
./.venv-win/Lib/site-packages/pygments/styles/inkpot.py
./.venv-win/Lib/site-packages/pygments/styles/lightbulb.py
./.venv-win/Lib/site-packages/pygments/styles/lilypond.py
./.venv-win/Lib/site-packages/pygments/styles/lovelace.py
./.venv-win/Lib/site-packages/pygments/styles/manni.py
./.venv-win/Lib/site-packages/pygments/styles/material.py
./.venv-win/Lib/site-packages/pygments/styles/monokai.py
./.venv-win/Lib/site-packages/pygments/styles/murphy.py
./.venv-win/Lib/site-packages/pygments/styles/native.py
./.venv-win/Lib/site-packages/pygments/styles/night_owl.py
./.venv-win/Lib/site-packages/pygments/styles/nord.py
./.venv-win/Lib/site-packages/pygments/styles/onedark.py
./.venv-win/Lib/site-packages/pygments/styles/paraiso_dark.py
./.venv-win/Lib/site-packages/pygments/styles/paraiso_light.py
./.venv-win/Lib/site-packages/pygments/styles/pastie.py
./.venv-win/Lib/site-packages/pygments/styles/perldoc.py
./.venv-win/Lib/site-packages/pygments/styles/rainbow_dash.py
./.venv-win/Lib/site-packages/pygments/styles/rrt.py
./.venv-win/Lib/site-packages/pygments/styles/sas.py
./.venv-win/Lib/site-packages/pygments/styles/solarized.py
./.venv-win/Lib/site-packages/pygments/styles/staroffice.py
./.venv-win/Lib/site-packages/pygments/styles/stata_dark.py
./.venv-win/Lib/site-packages/pygments/styles/stata_light.py
./.venv-win/Lib/site-packages/pygments/styles/tango.py
./.venv-win/Lib/site-packages/pygments/styles/trac.py
./.venv-win/Lib/site-packages/pygments/styles/vim.py
./.venv-win/Lib/site-packages/pygments/styles/vs.py
./.venv-win/Lib/site-packages/pygments/styles/xcode.py
./.venv-win/Lib/site-packages/pygments/styles/zenburn.py
./.venv-win/Lib/site-packages/pygments/token.py
./.venv-win/Lib/site-packages/pygments/unistring.py
./.venv-win/Lib/site-packages/pygments/util.py
./.venv-win/Lib/site-packages/pytest-9.2.0.dist-info/INSTALLER
./.venv-win/Lib/site-packages/pytest-9.2.0.dist-info/METADATA
./.venv-win/Lib/site-packages/pytest-9.2.0.dist-info/RECORD
./.venv-win/Lib/site-packages/pytest-9.2.0.dist-info/REQUESTED
./.venv-win/Lib/site-packages/pytest-9.2.0.dist-info/WHEEL
./.venv-win/Lib/site-packages/pytest-9.2.0.dist-info/entry_points.txt
./.venv-win/Lib/site-packages/pytest-9.2.0.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/pytest-9.2.0.dist-info/top_level.txt
./.venv-win/Lib/site-packages/pytest/__init__.py
./.venv-win/Lib/site-packages/pytest/__main__.py
./.venv-win/Lib/site-packages/pytest/py.typed
./.venv-win/Lib/site-packages/regex-2026.9.29.dist-info/INSTALLER
./.venv-win/Lib/site-packages/regex-2026.9.29.dist-info/METADATA
./.venv-win/Lib/site-packages/regex-2026.9.29.dist-info/RECORD
./.venv-win/Lib/site-packages/regex-2026.9.29.dist-info/REQUESTED
./.venv-win/Lib/site-packages/regex-2026.9.29.dist-info/WHEEL
./.venv-win/Lib/site-packages/regex-2026.9.29.dist-info/licenses/LICENSE.txt
./.venv-win/Lib/site-packages/regex-2026.9.29.dist-info/top_level.txt
./.venv-win/Lib/site-packages/regex/__init__.py
./.venv-win/Lib/site-packages/regex/_main.py
./.venv-win/Lib/site-packages/regex/_regex.cp315-win_amd64.pyd
./.venv-win/Lib/site-packages/regex/_regex_core.py
./.venv-win/Lib/site-packages/regex/tests/test_regex.py
./.venv-win/Lib/site-packages/requests-2.34.2.dist-info/INSTALLER
./.venv-win/Lib/site-packages/requests-2.34.2.dist-info/METADATA
./.venv-win/Lib/site-packages/requests-2.34.2.dist-info/RECORD
./.venv-win/Lib/site-packages/requests-2.34.2.dist-info/REQUESTED
./.venv-win/Lib/site-packages/requests-2.34.2.dist-info/WHEEL
./.venv-win/Lib/site-packages/requests-2.34.2.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/requests-2.34.2.dist-info/licenses/NOTICE
./.venv-win/Lib/site-packages/requests-2.34.2.dist-info/top_level.txt
./.venv-win/Lib/site-packages/requests/__init__.py
./.venv-win/Lib/site-packages/requests/__version__.py
./.venv-win/Lib/site-packages/requests/_internal_utils.py
./.venv-win/Lib/site-packages/requests/_types.py
./.venv-win/Lib/site-packages/requests/adapters.py
./.venv-win/Lib/site-packages/requests/api.py
./.venv-win/Lib/site-packages/requests/auth.py
./.venv-win/Lib/site-packages/requests/certs.py
./.venv-win/Lib/site-packages/requests/compat.py
./.venv-win/Lib/site-packages/requests/cookies.py
./.venv-win/Lib/site-packages/requests/exceptions.py
./.venv-win/Lib/site-packages/requests/help.py
./.venv-win/Lib/site-packages/requests/hooks.py
./.venv-win/Lib/site-packages/requests/models.py
./.venv-win/Lib/site-packages/requests/packages.py
./.venv-win/Lib/site-packages/requests/py.typed
./.venv-win/Lib/site-packages/requests/sessions.py
./.venv-win/Lib/site-packages/requests/status_codes.py
./.venv-win/Lib/site-packages/requests/structures.py
./.venv-win/Lib/site-packages/requests/utils.py
./.venv-win/Lib/site-packages/rich-15.0.0.dist-info/INSTALLER
./.venv-win/Lib/site-packages/rich-15.0.0.dist-info/METADATA
./.venv-win/Lib/site-packages/rich-15.0.0.dist-info/RECORD
./.venv-win/Lib/site-packages/rich-15.0.0.dist-info/REQUESTED
./.venv-win/Lib/site-packages/rich-15.0.0.dist-info/WHEEL
./.venv-win/Lib/site-packages/rich-15.0.0.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/rich/__init__.py
./.venv-win/Lib/site-packages/rich/__main__.py
./.venv-win/Lib/site-packages/rich/_emoji_codes.py
./.venv-win/Lib/site-packages/rich/_emoji_replace.py
./.venv-win/Lib/site-packages/rich/_export_format.py
./.venv-win/Lib/site-packages/rich/_extension.py
./.venv-win/Lib/site-packages/rich/_fileno.py
./.venv-win/Lib/site-packages/rich/_inspect.py
./.venv-win/Lib/site-packages/rich/_log_render.py
./.venv-win/Lib/site-packages/rich/_loop.py
./.venv-win/Lib/site-packages/rich/_null_file.py
./.venv-win/Lib/site-packages/rich/_palettes.py
./.venv-win/Lib/site-packages/rich/_pick.py
./.venv-win/Lib/site-packages/rich/_ratio.py
./.venv-win/Lib/site-packages/rich/_spinners.py
./.venv-win/Lib/site-packages/rich/_stack.py
./.venv-win/Lib/site-packages/rich/_timer.py
./.venv-win/Lib/site-packages/rich/_unicode_data/__init__.py
./.venv-win/Lib/site-packages/rich/_unicode_data/_versions.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode10-0-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode11-0-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode12-0-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode12-1-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode13-0-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode14-0-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode15-0-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode15-1-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode16-0-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode17-0-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode4-1-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode5-0-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode5-1-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode5-2-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode6-0-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode6-1-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode6-2-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode6-3-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode7-0-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode8-0-0.py
./.venv-win/Lib/site-packages/rich/_unicode_data/unicode9-0-0.py
./.venv-win/Lib/site-packages/rich/_win32_console.py
./.venv-win/Lib/site-packages/rich/_windows.py
./.venv-win/Lib/site-packages/rich/_windows_renderer.py
./.venv-win/Lib/site-packages/rich/_wrap.py
./.venv-win/Lib/site-packages/rich/abc.py
./.venv-win/Lib/site-packages/rich/align.py
./.venv-win/Lib/site-packages/rich/ansi.py
./.venv-win/Lib/site-packages/rich/bar.py
./.venv-win/Lib/site-packages/rich/box.py
./.venv-win/Lib/site-packages/rich/cells.py
./.venv-win/Lib/site-packages/rich/color.py
./.venv-win/Lib/site-packages/rich/color_triplet.py
./.venv-win/Lib/site-packages/rich/columns.py
./.venv-win/Lib/site-packages/rich/console.py
./.venv-win/Lib/site-packages/rich/constrain.py
./.venv-win/Lib/site-packages/rich/containers.py
./.venv-win/Lib/site-packages/rich/control.py
./.venv-win/Lib/site-packages/rich/default_styles.py
./.venv-win/Lib/site-packages/rich/diagnose.py
./.venv-win/Lib/site-packages/rich/emoji.py
./.venv-win/Lib/site-packages/rich/errors.py
./.venv-win/Lib/site-packages/rich/file_proxy.py
./.venv-win/Lib/site-packages/rich/filesize.py
./.venv-win/Lib/site-packages/rich/highlighter.py
./.venv-win/Lib/site-packages/rich/json.py
./.venv-win/Lib/site-packages/rich/jupyter.py
./.venv-win/Lib/site-packages/rich/layout.py
./.venv-win/Lib/site-packages/rich/live.py
./.venv-win/Lib/site-packages/rich/live_render.py
./.venv-win/Lib/site-packages/rich/logging.py
./.venv-win/Lib/site-packages/rich/markdown.py
./.venv-win/Lib/site-packages/rich/markup.py
./.venv-win/Lib/site-packages/rich/measure.py
./.venv-win/Lib/site-packages/rich/padding.py
./.venv-win/Lib/site-packages/rich/pager.py
./.venv-win/Lib/site-packages/rich/palette.py
./.venv-win/Lib/site-packages/rich/panel.py
./.venv-win/Lib/site-packages/rich/pretty.py
./.venv-win/Lib/site-packages/rich/progress.py
./.venv-win/Lib/site-packages/rich/progress_bar.py
./.venv-win/Lib/site-packages/rich/prompt.py
./.venv-win/Lib/site-packages/rich/protocol.py
./.venv-win/Lib/site-packages/rich/py.typed
./.venv-win/Lib/site-packages/rich/region.py
./.venv-win/Lib/site-packages/rich/repr.py
./.venv-win/Lib/site-packages/rich/rule.py
./.venv-win/Lib/site-packages/rich/scope.py
./.venv-win/Lib/site-packages/rich/screen.py
./.venv-win/Lib/site-packages/rich/segment.py
./.venv-win/Lib/site-packages/rich/spinner.py
./.venv-win/Lib/site-packages/rich/status.py
./.venv-win/Lib/site-packages/rich/style.py
./.venv-win/Lib/site-packages/rich/styled.py
./.venv-win/Lib/site-packages/rich/syntax.py
./.venv-win/Lib/site-packages/rich/table.py
./.venv-win/Lib/site-packages/rich/terminal_theme.py
./.venv-win/Lib/site-packages/rich/text.py
./.venv-win/Lib/site-packages/rich/theme.py
./.venv-win/Lib/site-packages/rich/themes.py
./.venv-win/Lib/site-packages/rich/traceback.py
./.venv-win/Lib/site-packages/rich/tree.py
./.venv-win/Lib/site-packages/ruff-0.17.6.dist-info/INSTALLER
./.venv-win/Lib/site-packages/ruff-0.17.6.dist-info/METADATA
./.venv-win/Lib/site-packages/ruff-0.17.6.dist-info/RECORD
./.venv-win/Lib/site-packages/ruff-0.17.6.dist-info/REQUESTED
./.venv-win/Lib/site-packages/ruff-0.17.6.dist-info/WHEEL
./.venv-win/Lib/site-packages/ruff-0.17.6.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/ruff-0.17.6.dist-info/sboms/ruff.cyclonedx.json
./.venv-win/Lib/site-packages/ruff/__init__.py
./.venv-win/Lib/site-packages/ruff/__main__.py
./.venv-win/Lib/site-packages/ruff/_find_ruff.py
./.venv-win/Lib/site-packages/shellingham-1.5.4.dist-info/INSTALLER
./.venv-win/Lib/site-packages/shellingham-1.5.4.dist-info/LICENSE
./.venv-win/Lib/site-packages/shellingham-1.5.4.dist-info/METADATA
./.venv-win/Lib/site-packages/shellingham-1.5.4.dist-info/RECORD
./.venv-win/Lib/site-packages/shellingham-1.5.4.dist-info/REQUESTED
./.venv-win/Lib/site-packages/shellingham-1.5.4.dist-info/WHEEL
./.venv-win/Lib/site-packages/shellingham-1.5.4.dist-info/top_level.txt
./.venv-win/Lib/site-packages/shellingham-1.5.4.dist-info/zip-safe
./.venv-win/Lib/site-packages/shellingham/__init__.py
./.venv-win/Lib/site-packages/shellingham/_core.py
./.venv-win/Lib/site-packages/shellingham/nt.py
./.venv-win/Lib/site-packages/shellingham/posix/__init__.py
./.venv-win/Lib/site-packages/shellingham/posix/_core.py
./.venv-win/Lib/site-packages/shellingham/posix/proc.py
./.venv-win/Lib/site-packages/shellingham/posix/ps.py
./.venv-win/Lib/site-packages/starlette-1.10.0.dist-info/INSTALLER
./.venv-win/Lib/site-packages/starlette-1.10.0.dist-info/METADATA
./.venv-win/Lib/site-packages/starlette-1.10.0.dist-info/RECORD
./.venv-win/Lib/site-packages/starlette-1.10.0.dist-info/REQUESTED
./.venv-win/Lib/site-packages/starlette-1.10.0.dist-info/WHEEL
./.venv-win/Lib/site-packages/starlette-1.10.0.dist-info/licenses/LICENSE.md
./.venv-win/Lib/site-packages/starlette/__init__.py
./.venv-win/Lib/site-packages/starlette/_exception_handler.py
./.venv-win/Lib/site-packages/starlette/_utils.py
./.venv-win/Lib/site-packages/starlette/applications.py
./.venv-win/Lib/site-packages/starlette/authentication.py
./.venv-win/Lib/site-packages/starlette/background.py
./.venv-win/Lib/site-packages/starlette/concurrency.py
./.venv-win/Lib/site-packages/starlette/config.py
./.venv-win/Lib/site-packages/starlette/convertors.py
./.venv-win/Lib/site-packages/starlette/datastructures.py
./.venv-win/Lib/site-packages/starlette/endpoints.py
./.venv-win/Lib/site-packages/starlette/exceptions.py
./.venv-win/Lib/site-packages/starlette/formparsers.py
./.venv-win/Lib/site-packages/starlette/middleware/__init__.py
./.venv-win/Lib/site-packages/starlette/middleware/authentication.py
./.venv-win/Lib/site-packages/starlette/middleware/base.py
./.venv-win/Lib/site-packages/starlette/middleware/body_limit.py
./.venv-win/Lib/site-packages/starlette/middleware/cors.py
./.venv-win/Lib/site-packages/starlette/middleware/errors.py
./.venv-win/Lib/site-packages/starlette/middleware/exceptions.py
./.venv-win/Lib/site-packages/starlette/middleware/gzip.py
./.venv-win/Lib/site-packages/starlette/middleware/httpsredirect.py
./.venv-win/Lib/site-packages/starlette/middleware/opentelemetry.py
./.venv-win/Lib/site-packages/starlette/middleware/sessions.py
./.venv-win/Lib/site-packages/starlette/middleware/trustedhost.py
./.venv-win/Lib/site-packages/starlette/middleware/wsgi.py
./.venv-win/Lib/site-packages/starlette/py.typed
./.venv-win/Lib/site-packages/starlette/requests.py
./.venv-win/Lib/site-packages/starlette/responses.py
./.venv-win/Lib/site-packages/starlette/routing.py
./.venv-win/Lib/site-packages/starlette/schemas.py
./.venv-win/Lib/site-packages/starlette/staticfiles.py
./.venv-win/Lib/site-packages/starlette/status.py
./.venv-win/Lib/site-packages/starlette/templating.py
./.venv-win/Lib/site-packages/starlette/testclient.py
./.venv-win/Lib/site-packages/starlette/types.py
./.venv-win/Lib/site-packages/starlette/websockets.py
./.venv-win/Lib/site-packages/tiktoken-0.14.0.dist-info/INSTALLER
./.venv-win/Lib/site-packages/tiktoken-0.14.0.dist-info/METADATA
./.venv-win/Lib/site-packages/tiktoken-0.14.0.dist-info/RECORD
./.venv-win/Lib/site-packages/tiktoken-0.14.0.dist-info/REQUESTED
./.venv-win/Lib/site-packages/tiktoken-0.14.0.dist-info/WHEEL
./.venv-win/Lib/site-packages/tiktoken-0.14.0.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/tiktoken-0.14.0.dist-info/top_level.txt
./.venv-win/Lib/site-packages/tiktoken/__init__.py
./.venv-win/Lib/site-packages/tiktoken/_educational.py
./.venv-win/Lib/site-packages/tiktoken/_tiktoken.cp315-win_amd64.pyd
./.venv-win/Lib/site-packages/tiktoken/core.py
./.venv-win/Lib/site-packages/tiktoken/load.py
./.venv-win/Lib/site-packages/tiktoken/model.py
./.venv-win/Lib/site-packages/tiktoken/py.typed
./.venv-win/Lib/site-packages/tiktoken/registry.py
./.venv-win/Lib/site-packages/tiktoken_ext/openai_public.py
./.venv-win/Lib/site-packages/typer-0.29.2.dist-info/INSTALLER
./.venv-win/Lib/site-packages/typer-0.29.2.dist-info/METADATA
./.venv-win/Lib/site-packages/typer-0.29.2.dist-info/RECORD
./.venv-win/Lib/site-packages/typer-0.29.2.dist-info/REQUESTED
./.venv-win/Lib/site-packages/typer-0.29.2.dist-info/WHEEL
./.venv-win/Lib/site-packages/typer-0.29.2.dist-info/entry_points.txt
./.venv-win/Lib/site-packages/typer-0.29.2.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/typer/.agents/skills/typer/SKILL.md
./.venv-win/Lib/site-packages/typer/__init__.py
./.venv-win/Lib/site-packages/typer/__main__.py
./.venv-win/Lib/site-packages/typer/_adapters.py
./.venv-win/Lib/site-packages/typer/_click/LICENSE.txt
./.venv-win/Lib/site-packages/typer/_click/__init__.py
./.venv-win/Lib/site-packages/typer/_click/_compat.py
./.venv-win/Lib/site-packages/typer/_click/_termui_impl.py
./.venv-win/Lib/site-packages/typer/_click/_textwrap.py
./.venv-win/Lib/site-packages/typer/_click/_winconsole.py
./.venv-win/Lib/site-packages/typer/_click/core.py
./.venv-win/Lib/site-packages/typer/_click/decorators.py
./.venv-win/Lib/site-packages/typer/_click/exceptions.py
./.venv-win/Lib/site-packages/typer/_click/formatting.py
./.venv-win/Lib/site-packages/typer/_click/globals.py
./.venv-win/Lib/site-packages/typer/_click/parser.py
./.venv-win/Lib/site-packages/typer/_click/py.typed
./.venv-win/Lib/site-packages/typer/_click/shell_completion.py
./.venv-win/Lib/site-packages/typer/_click/termui.py
./.venv-win/Lib/site-packages/typer/_click/utils.py
./.venv-win/Lib/site-packages/typer/_coercion.py
./.venv-win/Lib/site-packages/typer/_completion_classes.py
./.venv-win/Lib/site-packages/typer/_completion_shared.py
./.venv-win/Lib/site-packages/typer/_display.py
./.venv-win/Lib/site-packages/typer/_param_types.py
./.venv-win/Lib/site-packages/typer/_typing.py
./.venv-win/Lib/site-packages/typer/cli.py
./.venv-win/Lib/site-packages/typer/colors.py
./.venv-win/Lib/site-packages/typer/completion.py
./.venv-win/Lib/site-packages/typer/core.py
./.venv-win/Lib/site-packages/typer/exceptions.py
./.venv-win/Lib/site-packages/typer/main.py
./.venv-win/Lib/site-packages/typer/models.py
./.venv-win/Lib/site-packages/typer/params.py
./.venv-win/Lib/site-packages/typer/py.typed
./.venv-win/Lib/site-packages/typer/rich_utils.py
./.venv-win/Lib/site-packages/typer/testing.py
./.venv-win/Lib/site-packages/typer/utils.py
./.venv-win/Lib/site-packages/typing_extensions-4.16.0.dist-info/INSTALLER
./.venv-win/Lib/site-packages/typing_extensions-4.16.0.dist-info/METADATA
./.venv-win/Lib/site-packages/typing_extensions-4.16.0.dist-info/RECORD
./.venv-win/Lib/site-packages/typing_extensions-4.16.0.dist-info/REQUESTED
./.venv-win/Lib/site-packages/typing_extensions-4.16.0.dist-info/WHEEL
./.venv-win/Lib/site-packages/typing_extensions-4.16.0.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/typing_extensions.py
./.venv-win/Lib/site-packages/typing_inspection-0.4.5.dist-info/INSTALLER
./.venv-win/Lib/site-packages/typing_inspection-0.4.5.dist-info/METADATA
./.venv-win/Lib/site-packages/typing_inspection-0.4.5.dist-info/RECORD
./.venv-win/Lib/site-packages/typing_inspection-0.4.5.dist-info/REQUESTED
./.venv-win/Lib/site-packages/typing_inspection-0.4.5.dist-info/WHEEL
./.venv-win/Lib/site-packages/typing_inspection-0.4.5.dist-info/licenses/LICENSE
./.venv-win/Lib/site-packages/typing_inspection/__init__.py
./.venv-win/Lib/site-packages/typing_inspection/introspection.py
./.venv-win/Lib/site-packages/typing_inspection/py.typed
./.venv-win/Lib/site-packages/typing_inspection/typing_objects.py
./.venv-win/Lib/site-packages/typing_inspection/typing_objects.pyi
./.venv-win/Lib/site-packages/urllib3-2.8.0.dist-info/INSTALLER
./.venv-win/Lib/site-packages/urllib3-2.8.0.dist-info/METADATA
./.venv-win/Lib/site-packages/urllib3-2.8.0.dist-info/RECORD
./.venv-win/Lib/site-packages/urllib3-2.8.0.dist-info/REQUESTED
./.venv-win/Lib/site-packages/urllib3-2.8.0.dist-info/WHEEL
./.venv-win/Lib/site-packages/urllib3-2.8.0.dist-info/licenses/LICENSE.txt
./.venv-win/Lib/site-packages/urllib3/__init__.py
./.venv-win/Lib/site-packages/urllib3/_base_connection.py
./.venv-win/Lib/site-packages/urllib3/_collections.py
./.venv-win/Lib/site-packages/urllib3/_request_methods.py
./.venv-win/Lib/site-packages/urllib3/_version.py
./.venv-win/Lib/site-packages/urllib3/connection.py
./.venv-win/Lib/site-packages/urllib3/connectionpool.py
./.venv-win/Lib/site-packages/urllib3/contrib/__init__.py
./.venv-win/Lib/site-packages/urllib3/contrib/emscripten/__init__.py
./.venv-win/Lib/site-packages/urllib3/contrib/emscripten/connection.py
./.venv-win/Lib/site-packages/urllib3/contrib/emscripten/emscripten_fetch_worker.js
./.venv-win/Lib/site-packages/urllib3/contrib/emscripten/fetch.py
./.venv-win/Lib/site-packages/urllib3/contrib/emscripten/request.py
./.venv-win/Lib/site-packages/urllib3/contrib/emscripten/response.py
./.venv-win/Lib/site-packages/urllib3/contrib/pyopenssl.py
./.venv-win/Lib/site-packages/urllib3/contrib/socks.py
./.venv-win/Lib/site-packages/urllib3/exceptions.py
./.venv-win/Lib/site-packages/urllib3/fields.py
./.venv-win/Lib/site-packages/urllib3/filepost.py
./.venv-win/Lib/site-packages/urllib3/http2/__init__.py
./.venv-win/Lib/site-packages/urllib3/http2/connection.py
./.venv-win/Lib/site-packages/urllib3/http2/probe.py
./.venv-win/Lib/site-packages/urllib3/poolmanager.py
./.venv-win/Lib/site-packages/urllib3/py.typed
./.venv-win/Lib/site-packages/urllib3/response.py
./.venv-win/Lib/site-packages/urllib3/util/__init__.py
./.venv-win/Lib/site-packages/urllib3/util/connection.py
./.venv-win/Lib/site-packages/urllib3/util/proxy.py
./.venv-win/Lib/site-packages/urllib3/util/request.py
./.venv-win/Lib/site-packages/urllib3/util/response.py
./.venv-win/Lib/site-packages/urllib3/util/retry.py
./.venv-win/Lib/site-packages/urllib3/util/ssl_.py
./.venv-win/Lib/site-packages/urllib3/util/ssl_match_hostname.py
./.venv-win/Lib/site-packages/urllib3/util/ssltransport.py
./.venv-win/Lib/site-packages/urllib3/util/timeout.py
./.venv-win/Lib/site-packages/urllib3/util/url.py
./.venv-win/Lib/site-packages/urllib3/util/util.py
./.venv-win/Lib/site-packages/urllib3/util/wait.py
./.venv-win/Lib/site-packages/uvicorn-0.54.0.dist-info/INSTALLER
./.venv-win/Lib/site-packages/uvicorn-0.54.0.dist-info/METADATA
./.venv-win/Lib/site-packages/uvicorn-0.54.0.dist-info/RECORD
./.venv-win/Lib/site-packages/uvicorn-0.54.0.dist-info/REQUESTED
./.venv-win/Lib/site-packages/uvicorn-0.54.0.dist-info/WHEEL
./.venv-win/Lib/site-packages/uvicorn-0.54.0.dist-info/entry_points.txt
./.venv-win/Lib/site-packages/uvicorn-0.54.0.dist-info/licenses/LICENSE.md
./.venv-win/Lib/site-packages/uvicorn/__init__.py
./.venv-win/Lib/site-packages/uvicorn/__main__.py
./.venv-win/Lib/site-packages/uvicorn/_ansi.py
./.venv-win/Lib/site-packages/uvicorn/_compat.py
./.venv-win/Lib/site-packages/uvicorn/_subprocess.py
./.venv-win/Lib/site-packages/uvicorn/_types.py
./.venv-win/Lib/site-packages/uvicorn/config.py
./.venv-win/Lib/site-packages/uvicorn/importer.py
./.venv-win/Lib/site-packages/uvicorn/lifespan/__init__.py
./.venv-win/Lib/site-packages/uvicorn/lifespan/off.py
./.venv-win/Lib/site-packages/uvicorn/lifespan/on.py
./.venv-win/Lib/site-packages/uvicorn/logging.py
./.venv-win/Lib/site-packages/uvicorn/loops/__init__.py
./.venv-win/Lib/site-packages/uvicorn/loops/asyncio.py
./.venv-win/Lib/site-packages/uvicorn/loops/auto.py
./.venv-win/Lib/site-packages/uvicorn/loops/uvloop.py
./.venv-win/Lib/site-packages/uvicorn/loops/zuvloop.py
./.venv-win/Lib/site-packages/uvicorn/main.py
./.venv-win/Lib/site-packages/uvicorn/middleware/__init__.py
./.venv-win/Lib/site-packages/uvicorn/middleware/asgi2.py
./.venv-win/Lib/site-packages/uvicorn/middleware/message_logger.py
./.venv-win/Lib/site-packages/uvicorn/middleware/proxy_headers.py
./.venv-win/Lib/site-packages/uvicorn/middleware/wsgi.py
./.venv-win/Lib/site-packages/uvicorn/protocols/__init__.py
./.venv-win/Lib/site-packages/uvicorn/protocols/http/__init__.py
./.venv-win/Lib/site-packages/uvicorn/protocols/http/auto.py
./.venv-win/Lib/site-packages/uvicorn/protocols/http/auto_zttp_impl.py
./.venv-win/Lib/site-packages/uvicorn/protocols/http/flow_control.py
./.venv-win/Lib/site-packages/uvicorn/protocols/http/h11_impl.py
./.venv-win/Lib/site-packages/uvicorn/protocols/http/httptools_impl.py
./.venv-win/Lib/site-packages/uvicorn/protocols/http/zttp_h2_impl.py
./.venv-win/Lib/site-packages/uvicorn/protocols/http/zttp_impl.py
./.venv-win/Lib/site-packages/uvicorn/protocols/utils.py
./.venv-win/Lib/site-packages/uvicorn/protocols/websockets/__init__.py
./.venv-win/Lib/site-packages/uvicorn/protocols/websockets/auto.py
./.venv-win/Lib/site-packages/uvicorn/protocols/websockets/websockets_impl.py
./.venv-win/Lib/site-packages/uvicorn/protocols/websockets/websockets_sansio_impl.py
./.venv-win/Lib/site-packages/uvicorn/protocols/websockets/wsproto_impl.py
./.venv-win/Lib/site-packages/uvicorn/py.typed
./.venv-win/Lib/site-packages/uvicorn/server.py
./.venv-win/Lib/site-packages/uvicorn/supervisors/__init__.py
./.venv-win/Lib/site-packages/uvicorn/supervisors/basereload.py
./.venv-win/Lib/site-packages/uvicorn/supervisors/multiprocess.py
./.venv-win/Lib/site-packages/uvicorn/supervisors/statreload.py
./.venv-win/Lib/site-packages/uvicorn/supervisors/watchfilesreload.py
./.venv-win/Lib/site-packages/uvicorn/workers.py
./.venv-win/Scripts/activate
./.venv-win/Scripts/activate.bat
./.venv-win/Scripts/activate.csh
./.venv-win/Scripts/activate.fish
./.venv-win/Scripts/activate.nu
./.venv-win/Scripts/activate.ps1
./.venv-win/Scripts/activate.xsh
./.venv-win/Scripts/activate_this.py
./.venv-win/Scripts/deactivate.bat
./.venv-win/Scripts/fastapi.exe
./.venv-win/Scripts/httpx.exe
./.venv-win/Scripts/idna.exe
./.venv-win/Scripts/markdown-it.exe
./.venv-win/Scripts/normalizer.exe
./.venv-win/Scripts/py.test.exe
./.venv-win/Scripts/pydoc.bat
./.venv-win/Scripts/pygmentize.exe
./.venv-win/Scripts/pytest.exe
./.venv-win/Scripts/python.exe
./.venv-win/Scripts/pythonw.exe
./.venv-win/Scripts/ruff.exe
./.venv-win/Scripts/typer.exe
./.venv-win/Scripts/uvicorn.exe
./.venv-win/pyvenv.cfg
./AGENTS.md
./CONTEXT_LOG.md
./CONTEXT_LOG_TEMPLATE.md
./README.md
./SDD_LOG.md
./data/sample_incidents.json
./docs/ROADMAP.md
./docs/adr/000-template.md
./docs/adr/001-persistencia-sqlite-stdlib.md
./docs/adr/002-calculo-sla-horario-habil.md
./docs/adr/003-arquitectura-hexagonal.md
./docs/constitution.md
./progress_snapshot.md
./pyproject.toml
./pytest_out.txt
./specs/001-triage-endpoint-manual.md
./src/__init__.py
./src/adapters/__init__.py
./src/adapters/inbound/__init__.py
./src/adapters/inbound/api/__init__.py
./src/adapters/inbound/api/app.py
./src/adapters/inbound/api/schemas.py
./src/adapters/inbound/cli.py
./src/application/__init__.py
./src/application/services.py
./src/context_audit.py
./src/domain/__init__.py
./src/domain/models.py
./src/domain/sla_calculator.py
./src/domain/triage_rules.py
./src/incident_repository.py
./tests/conftest.py
./tests/test_spec_001_triage.py
./uv.lock

## Deliverables checklist
OK       AGENTS.md
OK       docs/ROADMAP.md
OK       docs/constitution.md
OK       .specify/memory/constitution.md
OK       docs/adr/000-template.md
OK       docs/adr/003-arquitectura-hexagonal.md
MISSING  docs/adr/004-persistencia-postgresql-y-runtime-contenedores.md
OK       .opencode/skills/hexagonal-architecture/SKILL.md
OK       .opencode/skills/bdd-acceptance/SKILL.md
MISSING  .opencode/skills/adr-writer/SKILL.md
OK       specs/001-triage-endpoint-manual.md
MISSING  specs/002-active-incidents-summary
MISSING  specs/003-incident-lifecycle-sla
MISSING  specs/004-postgres-container-runtime
MISSING  src/domain/ruff.toml
MISSING  src/application/ruff.toml
MISSING  src/adapters/inbound/ruff.toml
MISSING  src/adapters/outbound/sqlite_repository.py
MISSING  src/adapters/outbound/postgres_repository.py
MISSING  src/adapters/outbound/factory.py
MISSING  tests/test_spec_003_lifecycle_sla.py
MISSING  tests/test_spec_004_runtime_health.py
MISSING  Dockerfile
MISSING  .dockerignore
MISSING  docker-compose.yml
OK       SDD_LOG.md

## Ruff
I001 [*] Import block is un-sorted or un-formatted
  --> src/context_audit.py:11:1
   |
 9 |   """
10 |
11 | / import argparse
12 | | import ast
13 | | import json
14 | | from pathlib import Path
15 | | import re
16 | | from typing import Dict, List, Tuple
   | |____________________________________^
17 |
18 |   try:
   |
help: Organize imports
   |
13 | import json
14 + import re
15 | from pathlib import Path
   - import re
16 | from typing import Dict, List, Tuple
   |

UP035 `typing.Dict` is deprecated, use `dict` instead
  --> src/context_audit.py:16:1
   |
14 | from pathlib import Path
15 | import re
16 | from typing import Dict, List, Tuple
   | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
17 |
18 | try:
   |

UP035 `typing.List` is deprecated, use `list` instead
  --> src/context_audit.py:16:1
   |
14 | from pathlib import Path
15 | import re
16 | from typing import Dict, List, Tuple
   | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
17 |
18 | try:
   |

UP035 `typing.Tuple` is deprecated, use `tuple` instead
  --> src/context_audit.py:16:1
   |
14 | from pathlib import Path
15 | import re
16 | from typing import Dict, List, Tuple
   | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
17 |
18 | try:
   |

UP006 [*] Use `tuple` instead of `Tuple` for type annotation
  --> src/context_audit.py:26:67
   |
26 | def count_tokens(text: str, encoding_name: str = "o200k_base") -> Tuple[int, str]:
   |                                                                   ^^^^^
27 |     """Calcula la cantidad exacta de tokens usando `tiktoken` (o estimador BPE si no está activo).
   |
help: Replace with `tuple`
   |
25 |
   - def count_tokens(text: str, encoding_name: str = "o200k_base") -> Tuple[int, str]:
26 + def count_tokens(text: str, encoding_name: str = "o200k_base") -> tuple[int, str]:
27 |     """Calcula la cantidad exacta de tokens usando `tiktoken` (o estimador BPE si no está activo).
   |

S110 `try`-`except`-`pass` detected, consider logging the exception
  --> src/context_audit.py:39:9
   |
37 |               enc = tiktoken.get_encoding(encoding_name)
38 |               return len(enc.encode(text)), f"tiktoken ({encoding_name})"
39 | /         except Exception:
40 | |             pass
   | |________________^
41 |
42 |       # Respaldo BPE local en caso de ejecutar fuera del entorno virtual de `uv`
   |

BLE001 Do not catch blind exception: `Exception`
  --> src/context_audit.py:39:16
   |
37 |             enc = tiktoken.get_encoding(encoding_name)
38 |             return len(enc.encode(text)), f"tiktoken ({encoding_name})"
39 |         except Exception:
   |                ^^^^^^^^^
40 |             pass
   |

UP006 [*] Use `tuple` instead of `Tuple` for type annotation
  --> src/context_audit.py:55:38
   |
55 | def collect_brute_force_context() -> Tuple[str, List[str]]:
   |                                      ^^^^^
56 |     """Nivel 1: Simula `glob` + `read` sobre todos los archivos del repositorio."""
57 |     collected_parts: List[str] = []
   |
help: Replace with `tuple`
   |
54 |
   - def collect_brute_force_context() -> Tuple[str, List[str]]:
55 + def collect_brute_force_context() -> tuple[str, List[str]]:
56 |     """Nivel 1: Simula `glob` + `read` sobre todos los archivos del repositorio."""
   |

UP006 [*] Use `list` instead of `List` for type annotation
  --> src/context_audit.py:55:49
   |
55 | def collect_brute_force_context() -> Tuple[str, List[str]]:
   |                                                 ^^^^
56 |     """Nivel 1: Simula `glob` + `read` sobre todos los archivos del repositorio."""
57 |     collected_parts: List[str] = []
   |
help: Replace with `list`
   |
54 |
   - def collect_brute_force_context() -> Tuple[str, List[str]]:
55 + def collect_brute_force_context() -> Tuple[str, list[str]]:
56 |     """Nivel 1: Simula `glob` + `read` sobre todos los archivos del repositorio."""
   |

UP006 [*] Use `list` instead of `List` for type annotation
  --> src/context_audit.py:57:22
   |
55 | def collect_brute_force_context() -> Tuple[str, List[str]]:
56 |     """Nivel 1: Simula `glob` + `read` sobre todos los archivos del repositorio."""
57 |     collected_parts: List[str] = []
   |                      ^^^^
58 |     included_files: List[str] = []
   |
help: Replace with `list`
   |
56 |     """Nivel 1: Simula `glob` + `read` sobre todos los archivos del repositorio."""
   -     collected_parts: List[str] = []
57 +     collected_parts: list[str] = []
58 |     included_files: List[str] = []
   |

UP006 [*] Use `list` instead of `List` for type annotation
  --> src/context_audit.py:58:21
   |
56 |     """Nivel 1: Simula `glob` + `read` sobre todos los archivos del repositorio."""
57 |     collected_parts: List[str] = []
58 |     included_files: List[str] = []
   |                     ^^^^
59 |
60 |     for pattern in ("src/**/*.py", "data/*.json", "docs/adr/*.md"):
   |
help: Replace with `list`
   |
57 |     collected_parts: List[str] = []
   -     included_files: List[str] = []
58 +     included_files: list[str] = []
59 |
   |

UP006 [*] Use `tuple` instead of `Tuple` for type annotation
  --> src/context_audit.py:70:58
   |
70 | def collect_grep_and_read_context(target_symbol: str) -> Tuple[str, List[str]]:
   |                                                          ^^^^^
71 |     """Nivel 2: Simula un agente que hace `grep <symbol>` y luego `read_file` de cada archivo coincidente."""
72 |     collected_parts: List[str] = []
   |
help: Replace with `tuple`
   |
69 |
   - def collect_grep_and_read_context(target_symbol: str) -> Tuple[str, List[str]]:
70 + def collect_grep_and_read_context(target_symbol: str) -> tuple[str, List[str]]:
71 |     """Nivel 2: Simula un agente que hace `grep <symbol>` y luego `read_file` de cada archivo coincidente."""
   |

UP006 [*] Use `list` instead of `List` for type annotation
  --> src/context_audit.py:70:69
   |
70 | def collect_grep_and_read_context(target_symbol: str) -> Tuple[str, List[str]]:
   |                                                                     ^^^^
71 |     """Nivel 2: Simula un agente que hace `grep <symbol>` y luego `read_file` de cada archivo coincidente."""
72 |     collected_parts: List[str] = []
   |
help: Replace with `list`
   |
69 |
   - def collect_grep_and_read_context(target_symbol: str) -> Tuple[str, List[str]]:
70 + def collect_grep_and_read_context(target_symbol: str) -> Tuple[str, list[str]]:
71 |     """Nivel 2: Simula un agente que hace `grep <symbol>` y luego `read_file` de cada archivo coincidente."""
   |

UP006 [*] Use `list` instead of `List` for type annotation
  --> src/context_audit.py:72:22
   |
70 | def collect_grep_and_read_context(target_symbol: str) -> Tuple[str, List[str]]:
71 |     """Nivel 2: Simula un agente que hace `grep <symbol>` y luego `read_file` de cada archivo coincidente."""
72 |     collected_parts: List[str] = []
   |                      ^^^^
73 |     matched_files: List[str] = []
   |
help: Replace with `list`
   |
71 |     """Nivel 2: Simula un agente que hace `grep <symbol>` y luego `read_file` de cada archivo coincidente."""
   -     collected_parts: List[str] = []
72 +     collected_parts: list[str] = []
73 |     matched_files: List[str] = []
   |

UP006 [*] Use `list` instead of `List` for type annotation
  --> src/context_audit.py:73:20
   |
71 |     """Nivel 2: Simula un agente que hace `grep <symbol>` y luego `read_file` de cada archivo coincidente."""
72 |     collected_parts: List[str] = []
73 |     matched_files: List[str] = []
   |                    ^^^^
74 |
75 |     for py_file in sorted((PROJECT_ROOT / "src").glob("**/*.py")):
   |
help: Replace with `list`
   |
72 |     collected_parts: List[str] = []
   -     matched_files: List[str] = []
73 +     matched_files: list[str] = []
74 |
   |

UP006 [*] Use `list` instead of `List` for type annotation
  --> src/context_audit.py:93:18
   |
91 |     3. `textDocument/references` para ubicar únicamente las líneas donde se invoca `target_symbol`.
92 |     """
93 |     definitions: List[str] = []
   |                  ^^^^
94 |     type_signatures: List[str] = []
95 |     references: List[str] = []
   |
help: Replace with `list`
   |
92 |     """
   -     definitions: List[str] = []
93 +     definitions: list[str] = []
94 |     type_signatures: List[str] = []
   |

UP006 [*] Use `list` instead of `List` for type annotation
  --> src/context_audit.py:94:22
   |
92 |     """
93 |     definitions: List[str] = []
94 |     type_signatures: List[str] = []
   |                      ^^^^
95 |     references: List[str] = []
96 |     related_types = {"Incident", "SLARule", "SLAEvaluation", "TriageResult", "SLA_POLICY_TABLE"}
   |
help: Replace with `list`
   |
93 |     definitions: List[str] = []
   -     type_signatures: List[str] = []
94 +     type_signatures: list[str] = []
95 |     references: List[str] = []
   |

UP006 [*] Use `list` instead of `List` for type annotation
  --> src/context_audit.py:95:17
   |
93 |     definitions: List[str] = []
94 |     type_signatures: List[str] = []
95 |     references: List[str] = []
   |                 ^^^^
96 |     related_types = {"Incident", "SLARule", "SLAEvaluation", "TriageResult", "SLA_POLICY_TABLE"}
   |
help: Replace with `list`
   |
94 |     type_signatures: List[str] = []
   -     references: List[str] = []
95 +     references: list[str] = []
96 |     related_types = {"Incident", "SLARule", "SLAEvaluation", "TriageResult", "SLA_POLICY_TABLE"}
   |

SIM102 Use a single `if` statement instead of nested `if` statements
   --> src/context_audit.py:122:13
    |
121 |               # 2. Capturar constantes de política asociadas (ej. SLA_POLICY_TABLE)
122 | /             if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
123 | |                 if node.target.id in related_types:
    | |___________________________________________________^
124 |                       segment = ast.get_source_segment(source, node)
125 |                       type_signatures.append(
    |
help: Combine `if` statements using `and`

UP006 [*] Use `list` instead of `List` for type annotation
   --> src/context_audit.py:199:14
    |
197 | def run_format_comparison() -> None:
198 |     sample_path = PROJECT_ROOT / "data" / "sample_incidents.json"
199 |     records: List[Dict[str, str]] = json.loads(sample_path.read_text(encoding="utf-8"))
    |              ^^^^
200 |
201 |     json_pretty = json.dumps(records, indent=2, ensure_ascii=False)
    |
help: Replace with `list`
    |
198 |     sample_path = PROJECT_ROOT / "data" / "sample_incidents.json"
    -     records: List[Dict[str, str]] = json.loads(sample_path.read_text(encoding="utf-8"))
199 +     records: list[Dict[str, str]] = json.loads(sample_path.read_text(encoding="utf-8"))
200 |
    |

UP006 [*] Use `dict` instead of `Dict` for type annotation
   --> src/context_audit.py:199:19
    |
197 | def run_format_comparison() -> None:
198 |     sample_path = PROJECT_ROOT / "data" / "sample_incidents.json"
199 |     records: List[Dict[str, str]] = json.loads(sample_path.read_text(encoding="utf-8"))
    |                   ^^^^
200 |
201 |     json_pretty = json.dumps(records, indent=2, ensure_ascii=False)
    |
help: Replace with `dict`
    |
198 |     sample_path = PROJECT_ROOT / "data" / "sample_incidents.json"
    -     records: List[Dict[str, str]] = json.loads(sample_path.read_text(encoding="utf-8"))
199 +     records: List[dict[str, str]] = json.loads(sample_path.read_text(encoding="utf-8"))
200 |
    |

UP045 [*] Use `X | None` for type annotations
  --> src/domain/models.py:47:18
   |
45 |     status: IncidentStatus
46 |     created_at: datetime
47 |     resolved_at: Optional[datetime] = None
   |                  ^^^^^^^^^^^^^^^^^^
help: Convert to `X | None`
   |
46 |     created_at: datetime
   -     resolved_at: Optional[datetime] = None
47 +     resolved_at: datetime | None = None
48 |
   |

I001 [*] Import block is un-sorted or un-formatted
 --> src/domain/sla_calculator.py:3:1
  |
1 |   """Motor determinista de cálculo y evaluación de SLA para IncidentOps."""
2 |
3 | / from datetime import datetime, time, timedelta
4 | | from typing import Dict
5 | |
6 | | from src.domain.models import Incident, SLAEvaluation, SLARule, SeverityLevel
  | |_____________________________________________________________________________^
7 |
8 |   BUSINESS_START_HOUR = 8
  |
help: Organize imports
  |
5 |
  - from src.domain.models import Incident, SLAEvaluation, SLARule, SeverityLevel
6 + from src.domain.models import Incident, SeverityLevel, SLAEvaluation, SLARule
7 |
  |

UP035 `typing.Dict` is deprecated, use `dict` instead
 --> src/domain/sla_calculator.py:4:1
  |
3 | from datetime import datetime, time, timedelta
4 | from typing import Dict
  | ^^^^^^^^^^^^^^^^^^^^^^^
5 |
6 | from src.domain.models import Incident, SLAEvaluation, SLARule, SeverityLevel
  |

UP006 [*] Use `dict` instead of `Dict` for type annotation
  --> src/domain/sla_calculator.py:12:19
   |
10 | WEEKEND_START_WEEKDAY = 5
11 |
12 | SLA_POLICY_TABLE: Dict[SeverityLevel, SLARule] = {
   |                   ^^^^
13 |     "P0": SLARule(severity="P0", max_resolution_minutes=60, operates_24x7=True),
14 |     "P1": SLARule(severity="P1", max_resolution_minutes=240, operates_24x7=True),
   |
help: Replace with `dict`
   |
11 |
   - SLA_POLICY_TABLE: Dict[SeverityLevel, SLARule] = {
12 + SLA_POLICY_TABLE: dict[SeverityLevel, SLARule] = {
13 |     "P0": SLARule(severity="P0", max_resolution_minutes=60, operates_24x7=True),
   |

I001 [*] Import block is un-sorted or un-formatted
  --> src/domain/triage_rules.py:17:1
   |
15 |   """
16 |
17 | / import json
18 | | from pathlib import Path
19 | | import re
20 | | from typing import Dict, List, Optional, Tuple
21 | | import unicodedata
22 | |
23 | | from src.domain.models import ComponentName, SeverityLevel, TeamName, TriageResult
   | |__________________________________________________________________________________^
24 |
25 |   PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
   |
help: Organize imports
   |
17 | import json
18 + import re
19 + import unicodedata
20 | from pathlib import Path
   - import re
21 | from typing import Dict, List, Optional, Tuple
   - import unicodedata
22 |
   |

UP035 `typing.Dict` is deprecated, use `dict` instead
  --> src/domain/triage_rules.py:20:1
   |
18 | from pathlib import Path
19 | import re
20 | from typing import Dict, List, Optional, Tuple
   | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
21 | import unicodedata
   |

UP035 `typing.List` is deprecated, use `list` instead
  --> src/domain/triage_rules.py:20:1
   |
18 | from pathlib import Path
19 | import re
20 | from typing import Dict, List, Optional, Tuple
   | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
21 | import unicodedata
   |

UP035 `typing.Tuple` is deprecated, use `tuple` instead
  --> src/domain/triage_rules.py:20:1
   |
18 | from pathlib import Path
19 | import re
20 | from typing import Dict, List, Optional, Tuple
   | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
21 | import unicodedata
   |

UP045 [*] Use `X | None` for type annotations
  --> src/domain/triage_rules.py:38:44
   |
38 | def _extract_percentage(norm_text: str) -> Optional[int]:
   |                                            ^^^^^^^^^^^^^
39 |     """Extrae el mayor porcentaje entero mencionado en el texto."""
40 |     matches = re.findall(r"\b(\d{1,3})\s*%", norm_text)
   |
help: Convert to `X | None`
   |
37 |
   - def _extract_percentage(norm_text: str) -> Optional[int]:
38 + def _extract_percentage(norm_text: str) -> int | None:
39 |     """Extrae el mayor porcentaje entero mencionado en el texto."""
   |

UP006 [*] Use `tuple` instead of `Tuple` for type annotation
  --> src/domain/triage_rules.py:63:6
   |
61 | def _evaluate_rules(
62 |     norm_text: str,
63 | ) -> Tuple[SeverityLevel, ComponentName, TeamName, str, str]:
   |      ^^^^^
64 |     """Evalúa reglas de triaje por precedencia de riesgo, alcance y dominio."""
65 |     # 1. Precedencia de objeto de solicitud: cambios cosméticos de UI
   |
help: Replace with `tuple`
   |
62 |     norm_text: str,
   - ) -> Tuple[SeverityLevel, ComponentName, TeamName, str, str]:
63 + ) -> tuple[SeverityLevel, ComponentName, TeamName, str, str]:
64 |     """Evalúa reglas de triaje por precedencia de riesgo, alcance y dominio."""
   |

UP006 [*] Use `list` instead of `List` for type annotation
   --> src/domain/triage_rules.py:234:16
    |
232 | def _run_triage_audit() -> None:
233 |     """Ejecuta el motor actualizado sobre los 10 incidentes de prueba."""
234 |     incidents: List[Dict[str, str]] = json.loads(SAMPLE_DATA_PATH.read_text(encoding="utf-8"))
    |                ^^^^
235 |
236 |     print("=== Auditoría del Motor de Triaje Actualizado (`src/triage_rules.py`) ===")
    |
help: Replace with `list`
    |
233 |     """Ejecuta el motor actualizado sobre los 10 incidentes de prueba."""
    -     incidents: List[Dict[str, str]] = json.loads(SAMPLE_DATA_PATH.read_text(encoding="utf-8"))
234 +     incidents: list[Dict[str, str]] = json.loads(SAMPLE_DATA_PATH.read_text(encoding="utf-8"))
235 |
    |

UP006 [*] Use `dict` instead of `Dict` for type annotation
   --> src/domain/triage_rules.py:234:21
    |
232 | def _run_triage_audit() -> None:
233 |     """Ejecuta el motor actualizado sobre los 10 incidentes de prueba."""
234 |     incidents: List[Dict[str, str]] = json.loads(SAMPLE_DATA_PATH.read_text(encoding="utf-8"))
    |                     ^^^^
235 |
236 |     print("=== Auditoría del Motor de Triaje Actualizado (`src/triage_rules.py`) ===")
    |
help: Replace with `dict`
    |
233 |     """Ejecuta el motor actualizado sobre los 10 incidentes de prueba."""
    -     incidents: List[Dict[str, str]] = json.loads(SAMPLE_DATA_PATH.read_text(encoding="utf-8"))
234 +     incidents: List[dict[str, str]] = json.loads(SAMPLE_DATA_PATH.read_text(encoding="utf-8"))
235 |
    |

I001 [*] Import block is un-sorted or un-formatted
  --> src/incident_repository.py:12:1
   |
10 |   """
11 |
12 | / import argparse
13 | | from datetime import datetime, timedelta
14 | | import sqlite3
15 | | import time
16 | | from typing import Any, Dict, List
17 | |
18 | | from src.domain.models import Incident, SeverityLevel
19 | | from src.domain.sla_calculator import SLA_POLICY_TABLE, evaluate_sla_status
   | |___________________________________________________________________________^
help: Organize imports
   |
12 | import argparse
   - from datetime import datetime, timedelta
13 | import sqlite3
14 | import time
15 + from datetime import datetime, timedelta
16 | from typing import Any, Dict, List
   |

UP035 `typing.Dict` is deprecated, use `dict` instead
  --> src/incident_repository.py:16:1
   |
14 | import sqlite3
15 | import time
16 | from typing import Any, Dict, List
   | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
17 |
18 | from src.domain.models import Incident, SeverityLevel
   |

UP035 `typing.List` is deprecated, use `list` instead
  --> src/incident_repository.py:16:1
   |
14 | import sqlite3
15 | import time
16 | from typing import Any, Dict, List
   | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
17 |
18 | from src.domain.models import Incident, SeverityLevel
   |

UP006 [*] Use `list` instead of `List` for type annotation
  --> src/incident_repository.py:73:21
   |
71 |             "frontend-ui",
72 |         ]
73 |         severities: List[SeverityLevel] = ["P0", "P1", "P2", "P3"]
   |                     ^^^^
74 |         statuses = ["RESOLVED", "RESOLVED", "RESOLVED", "OPEN", "IN_PROGRESS"]
75 |         base_time = datetime(2026, 11, 1, 8, 0, 0)
   |
help: Replace with `list`
   |
72 |         ]
   -         severities: List[SeverityLevel] = ["P0", "P1", "P2", "P3"]
73 +         severities: list[SeverityLevel] = ["P0", "P1", "P2", "P3"]
74 |         statuses = ["RESOLVED", "RESOLVED", "RESOLVED", "OPEN", "IN_PROGRESS"]
   |

UP006 [*] Use `list` instead of `List` for type annotation
   --> src/incident_repository.py:109:10
    |
107 |     def get_active_incidents_summary(
108 |         self, component_filter: str, reference_time: datetime
109 |     ) -> List[Dict[str, Any]]:
    |          ^^^^
110 |         """Obtiene el resumen de incidentes activos para un componente específico.
    |
help: Replace with `list`
    |
108 |         self, component_filter: str, reference_time: datetime
    -     ) -> List[Dict[str, Any]]:
109 +     ) -> list[Dict[str, Any]]:
110 |         """Obtiene el resumen de incidentes activos para un componente específico.
    |

UP006 [*] Use `dict` instead of `Dict` for type annotation
   --> src/incident_repository.py:109:15
    |
107 |     def get_active_incidents_summary(
108 |         self, component_filter: str, reference_time: datetime
109 |     ) -> List[Dict[str, Any]]:
    |               ^^^^
110 |         """Obtiene el resumen de incidentes activos para un componente específico.
    |
help: Replace with `dict`
    |
108 |         self, component_filter: str, reference_time: datetime
    -     ) -> List[Dict[str, Any]]:
109 +     ) -> List[dict[str, Any]]:
110 |         """Obtiene el resumen de incidentes activos para un componente específico.
    |

UP006 [*] Use `list` instead of `List` for type annotation
   --> src/incident_repository.py:120:18
    |
118 |         all_rows = cursor.fetchall()
119 |
120 |         results: List[Dict[str, Any]] = []
    |                  ^^^^
121 |         for row in all_rows:
122 |             if row["status"] not in ("OPEN", "IN_PROGRESS"):
    |
help: Replace with `list`
    |
119 |
    -         results: List[Dict[str, Any]] = []
120 +         results: list[Dict[str, Any]] = []
121 |         for row in all_rows:
    |

UP006 [*] Use `dict` instead of `Dict` for type annotation
   --> src/incident_repository.py:120:23
    |
118 |         all_rows = cursor.fetchall()
119 |
120 |         results: List[Dict[str, Any]] = []
    |                       ^^^^
121 |         for row in all_rows:
122 |             if row["status"] not in ("OPEN", "IN_PROGRESS"):
    |
help: Replace with `dict`
    |
119 |
    -         results: List[Dict[str, Any]] = []
120 +         results: List[dict[str, Any]] = []
121 |         for row in all_rows:
    |

Found 41 errors.
[*] 29 fixable with `--fix`.

## Pytest
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- /mnt/c/users/pabli/github/starter-project/.venv/bin/python
cachedir: .pytest_cache
rootdir: /mnt/c/users/pabli/github/starter-project
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.16.0
collecting ... collected 4 items

tests/test_spec_001_triage.py::test_http_payments_502_returns_p0 PASSED  [ 25%]
tests/test_spec_001_triage.py::test_http_locked_account_does_not_false_positive_p0 PASSED [ 50%]
tests/test_spec_001_triage.py::test_http_blank_inputs_return_422 PASSED  [ 75%]
tests/test_spec_001_triage.py::test_cli_parity_and_blank_input PASSED    [100%]

=============================== warnings summary ===============================
.venv/lib/python3.12/site-packages/fastapi/testclient.py:1
  /mnt/c/users/pabli/github/starter-project/.venv/lib/python3.12/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
========================= 4 passed, 1 warning in 0.46s =========================

## Docker compose

The command 'docker' could not be found in this WSL 2 distro.
We recommend to activate the WSL integration in Docker Desktop settings.

For details about using Docker Desktop with WSL 2, visit:

https://docs.docker.com/go/wsl2/


## Key files

### pyproject.toml
[project]
name = "incidentops-starter"
version = "0.1.0"
description = "Proyecto semilla IncidentOps para Semana 1 de Ingeniería de Software Asistida por IA (ISIA)"
readme = "README.md"
requires-python = ">=3.10"
dependencies = [
    "fastapi>=0.162.5",
    "pydantic>=2.14.4",
    "tiktoken>=0.8.0",
    "typer>=0.29.1",
    "uvicorn>=0.54.0",
]

[tool.uv]
package = false

[dependency-groups]
dev = [
    "httpx>=0.28.1",
    "pytest>=9.2.0",
    "ruff>=0.17.6",
]

[tool.pytest.ini_options]
pythonpath = ["."]
testpaths = ["tests"]


### AGENTS.md
# AGENTS.md — IncidentOps starter project (Semana 1)

Python backend gestionado con `uv`. Ejecuta todo desde la raíz del repositorio
(`.../starter-project`). La **Constitución** (`docs/constitution.md`) prevalece sobre
este archivo ante cualquier conflicto.

## Setup

- Requisitos: Python >=3.10 y [`uv`](https://docs.astral.sh/uv/).
- `uv sync` crea `.venv` e instala las dependencias declaradas en `pyproject.toml` /
  `uv.lock` (FastAPI, Pydantic v2, Typer, uvicorn, tiktoken; desarrollo: pytest, httpx).
- `.venv/`, `__pycache__/`, `*.db`, `.env` están en `.gitignore`.

## Comandos (desde la raíz)

| Comando | Propósito |
|---|---|
| `uv run pytest -v` | Verificación principal: pruebas de aceptación BDD (4 escenarios de la spec 001). |
| `uv run python -m src.adapters.inbound.cli triage --incident-id ... --raw-text ...` | Triaje desde terminal (salida JSON; código `0` / `1`). |
| `uv run python -m src.domain.sla_calculator` | Aserts deterministas de SLA (P0/P1 24/7, P2/P3 horario hábil, escalamiento). |
| `uv run python -m src.domain.triage_rules` | Tabla de triaje de los 10 incidentes de `data/sample_incidents.json`. |
| `uv run python -m src.incident_repository --records 10000` | Benchmark SQLite (anti-patrón N+1 intencional). |
| `uv run python -m src.context_audit --symbol <nombre>` | Auditoría de tokens (fuerza bruta vs grep vs LSP/AST). |
| `uv run python -m src.context_audit --compare-formats` | Comparación de tokens JSON/YAML/CSV. |

Configuración de pytest en `pyproject.toml`: `pythonpath = ["."]`, `testpaths = ["tests"]`.

## entrypoints / imports

- Los módulos se ejecutan como `src.<module>`; los imports usan `from src.domain.models import ...`.
- `pyproject.toml` fija `[tool.uv] package = false`: el proyecto no se instala como paquete.

## Convenciones vigentes (verificadas)

- Arquitectura Hexagonal (ADR-003): núcleo puro en `src/domain/`; caso de uso compartido en
  `src/application/services.py` (`IncidentService.triage_incident`, `ValidationError`);
  adaptadores primarios en `src/adapters/inbound/` (API REST y CLI); adaptadores
  secundarios intercambiables en `src/adapters/outbound/`. Las dependencias apuntan hacia adentro.
- La validación de entradas vacías/solo espacios vive **solo** en `IncidentService`: la API
  la mapea a `422` y la CLI a código de salida `1`; no se duplica en los adaptadores.
- Usa `Optional[...]`, no `X | None` (compatibilidad con versiones <3.10).
- Contratos públicos intactos: no reescribir los tipos de dominio ni las firmas de
  `evaluate_sla_status`, `get_sla_rule_for_severity` o `classify_incident_report`.
- `src/domain/sla_calculator.py` debe ser determinista y puro: sin `datetime.now()`.

## Política de SLA (`src/domain/sla_calculator.py`, ADR-002)

- P0 (60 min) y P1 (240 min): calendario continuo 24/7.
- P2 (480 min) y P3 (1440 min): solo horario hábil, L–V 08:00–18:00 (600 min/día).
- `_calculate_business_minutes(start, end)`: iteración diaria O(D), acumula segundos y
  trunca una sola vez al final.
- `end_time = resolved_at or reference_time` congela el reloj.
- `requires_escalation = status != "RESOLVED" and resolved_at is None and elapsed >= 75%`.

## Triaje (`src/domain/triage_rules.py`)

- Severidades P0–P3; componentes y equipos son vocabularios cerrados (`src/domain/models.py`).
- Clasificar por impacto real, nunca por palabras de prisa ("hoy", "urgente" son trampas léxicas).
- Clave de duplicados: `<componente>:<categoría>` en minúsculas y kebab-case.
- Sin coincidencia: `P3`, `reporting-api`, `Platform-SRE`, rationale explícito.

## Estructura de directorios

- `src/domain/` — entidades y reglas de negocio puras.
- `src/application/` — casos de uso compartidos.
- `src/adapters/inbound/` — API REST (`api/`) y CLI (`cli.py`).
- `src/adapters/outbound/` — persistencia intercambiable (futura).
- `data/` — `sample_incidents.json` (10 incidentes).
- `docs/adr/` — ADRs; `000-template.md` es la plantilla MADR.
- `specs/` — especificaciones BDD por hito.
- `tests/` — pruebas de aceptación con pytest.
- `uv.lock` — no editar a mano; regenerar con `uv lock` si cambian dependencias.

## Referencias

- `docs/constitution.md` — constitución del proyecto (prevalece sobre este archivo).
- `docs/ROADMAP.md` — hitos H001–H004.
- `docs/adr/003-arquitectura-hexagonal.md` — decisión arquitectónica adoptada.
- `specs/001-triage-endpoint-manual.md` — contrato y escenarios BDD del H001.

### docs/ROADMAP.md
# Roadmap — IncidentOps

| Hito | Enfoque | Qué habilita (producto / operaciones) |
|---|---|---|
| H001 — Triaje multi-interfaz | Clasificación y enrutamiento determinista de reportes | Consumo inmediato sin persistencia, desde web y terminal |
| H002 — Resumen de incidentes activos | Consulta de incidentes activos, incumplimientos de SLA y filtro por componente | Visibilidad operativa desde web y terminal |
| H003 — Ciclo de vida, duplicados y SLA | Registro persistente de incidentes, detección de duplicados abiertos, auditoría de SLA | Trazabilidad y control de SLA en cualquier instante de referencia |
| H004 — Persistencia relacional dedicada y runtime en contenedores | Base de datos relacional dedicada y ejecución contenedor reproducible | Ejecución reproducible con chequeo real de conectividad operativa |

### docs/constitution.md
# Constitución del Proyecto — IncidentOps

## 1. Dominio determinista único
Existe un único motor de reglas de negocio y no se duplica en capas externas:
- Severidades `P0`–`P3`; `P0`/`P1` operan 24/7 y `P2`/`P3` en horario hábil (L–V 08:00–18:00).
- Escalamiento preventivo al 75 % del SLA; persiste tras el incumplimiento.
- Equipos válidos: `Backend-Core`, `Platform-SRE`, `Data-DBA`, `Security-IAM`.
- Estados de incidente: `OPEN`, `IN_PROGRESS`, `ESCALATION_REQUIRED`, `RESOLVED`.
- Clave de duplicados: `<componente>:<categoría>` (minúsculas, kebab-case).
Estas reglas residen únicamente en el núcleo de dominio.

## 2. Arquitectura Hexagonal (ADR-003)
- Núcleo puro en `src/domain/` sin dependencias de frameworks ni de motor de BD.
- Puertos secundarios con `typing.Protocol` y casos de uso compartidos en `src/application/` (orquestados por `IncidentService`).
- Adaptadores primarios en `src/adapters/inbound/`: API REST y CLI; el núcleo queda preparado para un futuro adaptador MCP sin duplicar lógica.
- Adaptadores secundarios intercambiables en `src/adapters/outbound/`: SQLite por defecto; cualquier cambio de motor de BD requiere su propio ADR previo.

## 3. Gobernanza técnica y calidad
- Python >=3.10 gestionado con `uv`.
- FastAPI + Pydantic v2 para REST; Typer para CLI.
- SQLite3 de la biblioteca estándar, sin ORMs pesados.
- Especificación BDD (`Given / When / Then`) y pruebas de aceptación automatizadas con `pytest`.
- Cualquier decisión arquitectónica estructural y difícil de revertir requiere un ADR (plantilla MADR) antes de implementar.

### SDD_LOG.md
# Bitácora de Desarrollo Guiado por Especificaciones — Semana 2 (`SDD_LOG.md`)
**Estudiante(s)**: `[Nombre completo]`
**Fecha**: `[YYYY-MM-DD]`
**Modelos Utilizados en OpenCode (Plan/Razonamiento vs. Build/Implementación)**: `[Ej.
Modelo gratuito OpenCode Connect / Modelo de Razonamiento para Clarify y Plan / Modelo
rápido para Implement]`
---
## 1. Elicitación con `/speckit.clarify` y Auditoría con `/speckit.analyze`
### 1.1 Feature `003-incident-lifecycle-sla`
- **Ambigüedades y casos borde detectados con `/speckit.clarify`**: `[3+ puntos
concretos]`
- **Hallazgos o validaciones de `/speckit.analyze` antes de implementar**: `[Resumen]`
### 1.2 Feature `004-postgres-container-runtime`
- **Ambigüedades y RNF aclarados antes de diseñar PostgreSQL/Compose**: `[3+ puntos
concretos]`
---
## 2. Comparación Crítica: SDD Manual (Iteración 1) vs. GitHub Spec Kit (Iteración 2 y
Retos)
| Dimensión Comparada | SDD Manual (Iteración 1: `001`) | GitHub Spec Kit (Iteración 2 y
Retos: `002`–`004`) |
| :--- | :--- | :--- |
| **Separación *QUÉ* vs. *CÓMO* vs. *TAREAS*** | | |
| **Gestión de ambigüedades (`/speckit.clarify`)** | | |
| **Consistencia contra la Constitución (`/speckit.analyze`)** | | |
| **Riesgo de verbosidad / exceso de Markdown** | | |
- **Análisis basado en MartinFowler.com (Birgitta Böckeler)**:
1. De los tres niveles descritos por Böckeler (**Spec-first**, **Spec-anchored**,
**Spec-as-source**), ¿en cuál ubicas este proyecto de *IncidentOps* y por qué?
2. Böckeler advierte que los *toolkits* SDD pueden generar "montañas de Markdown"
difíciles de revisar para un humano. ¿Qué técnicas aplicaste (concisión en
`docs/ROADMAP.md`, curaduría en `clarify`/`plan`/`tasks` y pruebas deterministas en
`pytest`) para evitar aprobar especificaciones verbosas a ciegas?
---
## 3. *Commands* vs. *Agent Skills*, Arquitectura Hexagonal, ADRs y Uso de *Reasoning*

- **Diferencia entre *Commands* (`/speckit.*`) y *Agent Skills* (`hexagonal-
architecture`, `bdd-acceptance`, `adr-writer`)**: Explica cómo OpenCode carga las

*skills* bajo demanda y por qué fue necesario seguir el orden causal ADR $\rightarrow$
Constitución $\rightarrow$ Hito tanto en clase (`ADR-003` antes de
`docs/constitution.md`) como en el Reto 2 (`ADR-004` y actualización de
`.specify/memory/constitution.md` antes de especificar e implementar el Hito `004`).
- **Valor de la Arquitectura Hexagonal**: Explica cómo compartir `IncidentService` e
`IncidentRepositoryPort` facilitó exponer FastAPI, Typer y el adaptador PostgreSQL sin
tocar el dominio (y cómo prepara la incorporación de futuros adaptadores).
- **Uso intencional de *Reasoning / Extended Thinking* en OpenCode**: ¿En qué comandos
(`/speckit.clarify`, `/speckit.plan`, `/speckit.analyze`) aportó mayor valor el
razonamiento extendido y en cuáles (`/speckit.implement`) resultó más eficiente un
modelo rápido?
Universidad Nacional de Colombia – Ingeniería de Software Asistida por Inteligencia Artificial (ISIA)

Página 8 de 11

---
## 4. Evidencia de Verificación Determinista
- **Análisis estático de fronteras hexagonales (`uv run ruff check src/`)**:
```text
[Pega aquí la salida de uv run ruff check src/ mostrando All checks passed!]
```
- **Salida completa de `uv run pytest -v`**:
```text
[Pega aquí la salida completa de uv run pytest -v con el 100% de las pruebas en PASSED]
```
- **Evidencia de CLI Typer y containerización (`docker compose config` / `docker compose
up --build`)**:
```text
[Pega aquí la salida de al menos dos subcomandos CLI y de docker compose]
```
### docs/adr/000-template.md
# ADR-000: [Título Corto de la Decisión Arquitectónica]

- **Estado**: Propuesto | Aceptado | Reemplazado por ADR-XXX
- **Fecha**: YYYY-MM-DD
- **Autor(es)**: [Nombre del Ingeniero / Equipo]
- **Reemplaza a**: *(Opcional: `ADR-XXX`, parcial o totalmente)*

---

## 1. Contexto y Problema
Describe **una sola decisión arquitectónica estructural y difícil de revertir**, el
contexto de negocio o técnico que la motiva y las restricciones vigentes. No dupliques
requisitos funcionales de `spec.md` ni listas tácticas de tareas o archivos de
`plan.md`.

---

## 2. Opciones Consideradas
Documenta al menos **2 opciones arquitectónicas reales** (sin opciones de relleno):

1. **Opción A — [Nombre de la opción]**:
   - *Ventajas*: ...
   - *Desventajas*: ...
2. **Opción B — [Nombre de la opción]**:
   - *Ventajas*: ...
   - *Desventajas*: ...

---

## 3. Decisión Arquitectónica
Explica claramente cuál opción fue elegida y **por qué**. *(Opcional: incluye un
diagrama **Mermaid** únicamente si clarifica fronteras arquitectónicas, capas o
topología de componentes; nunca uses diagramas de flujo `if/else` algorítmicos).*

---

## 4. Consecuencias y Trade-offs
- **Positivas**: Beneficios estructurales en desacoplamiento, mantenibilidad,
escalabilidad o portabilidad.
- **Negativas / Trade-offs**: Complejidad adicional asumida, restricciones operativas
o costos de mantenimiento.

### docs/adr/001-persistencia-sqlite-stdlib.md
# ADR-001: Persistencia de Incidentes con SQLite de la Biblioteca Estándar (sin ORM)

- **Estado**: Aceptado
- **Fecha**: 2026-11-24
- **Autor(es)**: Equipo de Arquitectura & SRE — IncidentOps
- **Reemplaza a**: Ninguno

---

## 1. Contexto y Problema

Este ADR formaliza de forma retroactiva una decisión ya vigente desde la Semana 1: el repositorio de persistencia de IncidentOps utiliza `sqlite3` de la biblioteca estándar de Python, sin ORMs ni dependencias externas. El proyecto carecía hasta ahora de un ADR que documentara esta decisión estructural y difícil de revertir. La Constitución y ADR-003 establecen que el motor de persistencia es intercambiable tras un puerto y que cambiarlo requiere su propio ADR.

---

## 2. Opciones Consideradas

1. **Opción A — `sqlite3` de la biblioteca estándar (sin ORM)**:
   - *Ventajas*: Cero dependencias externas; compatible con Python >= 3.10 sin instalar paquetes adicionales; determinista y sencillo de auditar; suficiente para el volumen actual de datos y para el repositorio en memoria usado en pruebas de rendimiento; desacopla el dominio de cualquier tecnología de mapeo objeto-relacional.
   - *Desventajas*: Requiere mapeo manual entre filas de SQL y objetos de dominio; no dispone de capa automática de migraciones de esquema ni de lazy-loading.

2. **Opción B — ORM como SQLAlchemy**:
   - *Ventajas*: Portabilidad teórica hacia otros motores relacionales; migraciones automatizadas; mapeo objeto-relacional que reduce el código de acceso a datos.
   - *Desventajas*: Añade el costo de una dependencia externa pesada y de configuración/mapeo adicional frente a un esquema pequeño y estable, sin aportar valor al alcance actual.

---

## 3. Decisión Arquitectónica

Se aprueba la **Opción A**: `sqlite3` de la biblioteca estándar, sin ORM, como motor de persistencia por defecto. La elección se justifica por méritos técnicos: cero dependencias externas, determinismo y facilidad de auditoría, suficiencia para el volumen actual de datos, y el hecho de que el motor queda aislado en el adaptador secundario tras un puerto definido en la capa de aplicación, lo que lo hace intercambiable. La Constitución y ADR-003 son consistentes con esta decisión.

---

## 4. Consecuencias y Trade-offs

- **Positivas**: Cero dependencias externas; dominio puro sin acoplamiento a tecnologías de mapeo objeto-relacional; persistencia intercambiable vía puerto de aplicación; alineamiento con la Constitución y ADR-003.
- **Negativas / Trade-offs**: Código de mapeo manual objeto-fila; ausencia de migraciones automáticas de esquema; cualquier evolución hacia otro motor de base de datos requerirá un nuevo ADR previo.

### docs/adr/002-calculo-sla-horario-habil.md
# ADR-002: Cálculo Determinista de SLA en Horario Hábil y Persistencia de Escalamiento

- **Estado**: Aceptado
- **Fecha**: 2026-11-17
- **Autor(es)**: Equipo de Arquitectura & SRE — IncidentOps
- **Componentes Afectados**: `src/sla_calculator.py`

---

## 1. Contexto y Problema

El motor determinista de evaluación de SLA de IncidentOps (`evaluate_sla_status` en `src/sla_calculator.py`) calcula actualmente el tiempo transcurrido mediante una resta continua de calendario (`(end_time - incident.created_at).total_seconds() // 60`) para todos los niveles de severidad. Este comportamiento presenta dos defectos críticos en producción:

1. **Incumplimiento de la política de horario hábil (`operates_24x7=False`):** De acuerdo con `SLA_POLICY_TABLE`, únicamente los incidentes críticos `P0` (60 min) y `P1` (240 min) operan bajo un esquema continuo 24/7. Los incidentes `P2` (480 min) y `P3` (1440 min) tienen `operates_24x7=False` y deben contabilizar exclusivamente los minutos transcurridos dentro del horario laboral (lunes a viernes, de `08:00:00` a `18:00:00`). Contar noches y fines de semana genera falsos incumplimientos masivos (`is_breached=True`) cada lunes por la mañana.
2. **Apagado prematuro de `requires_escalation` y desincronización de cierre:** La expresión original `incident.status != "RESOLVED" and not is_breached and elapsed_minutes >= escalation_limit` desactiva `requires_escalation` exactamente en el instante en que el incidente supera el 100 % de su SLA (`is_breached=True`), ocultando incidentes abiertos y vencidos de las colas de escalamiento operativo. Adicionalmente, mientras `end_time` congela el reloj usando `incident.resolved_at or reference_time`, la bandera `requires_escalation` solo comprobaba `incident.status != "RESOLVED"`, exponiendo falsos escalamientos si existe desincronización entre `resolved_at` y `status`.

### Restricciones del Sistema
- **Cero dependencias externas:** Solo se permite la librería estándar de Python (`datetime`, `time`, `timedelta`, `typing`).
- **Contratos públicos inmutables:** Deben mantenerse intactas las firmas de `SLA_POLICY_TABLE`, `get_sla_rule_for_severity` y `evaluate_sla_status`, sin modificar `src/models.py`.
- **Determinismo y pureza:** El motor debe ser una función pura sin efectos secundarios ni lecturas del reloj del sistema (`datetime.now()`).

---

## 2. Alternativas Evaluadas

| Alternativa | Descripción | Ventajas | Desventajas |
| :--- | :--- | :--- | :--- |
| **Opción 1: Iteración diaria por intersección de intervalos $O(D)$ [Elegida]** | Recorrer cada fecha calendario desde `created_at.date()` hasta `end_time.date()` en pasos de 1 día, acumulando los segundos de intersección `[max(created_at, 08:00), min(end_time, 18:00)]` cuando `weekday() < 5`. | Lógica uniforme sin bifurcaciones entre casos intra-día y multi-día; alta legibilidad; elimina errores *off-by-one* en bordes de fin de semana; tiempo de ejecución despreciable (~1–5 $\mu\text{s}$ para ventanas operativas típicas). | Complejidad lineal respecto al número de días calendario $D$ entre creación y cierre. |
| **Opción 2: Cálculo aritmético cerrado por semanas $O(1)$** | Calcular semanas completas mediante división entera (`days // 7 * 3000` min) y resolver aritméticamente los días residuales y fracciones de inicio/fin. | Complejidad temporal constante $O(1)$ independiente de la duración del incidente. | Alta complejidad cognitiva; requiere múltiples ramas condicionales según si `created_at` y `end_time` caen antes, dentro o después de la jornada laboral o en fin de semana; alto riesgo de errores *off-by-one*. |
| **Opción 3: Objeto de dominio `BusinessCalendar` inyectable** | Extraer reglas de calendario, jornadas y feriados a una clase de dominio `BusinessCalendar` inyectada en `evaluate_sla_status`. | Facilita configuraciones multi-región o calendarios de feriados personalizados a futuro. | Rompe o sobrecarga el contrato actual de `evaluate_sla_status(incident, reference_time)` y añade sobre-ingeniería innecesaria para la política estática actual. |

*Nota de diseño:* También se descartó descomponer el intervalo en "día inicial + días intermedios completos + día final", ya que obliga a bifurcar cuando `created_at.date() == end_time.date()` y duplica la lógica de acotamiento horario.

---

## 3. Decisión Arquitectónica

Se aprueba la **Opción 1 (Iteración diaria por intersección de intervalos $O(D)$)** junto con la corrección de la regla de escalamiento preventivo y cierre:

1. **Definición formal de la ventana hábil:**
   - Días hábiles: lunes (`weekday() == 0`) a viernes (`weekday() == 4`), filtrados mediante `current_date.weekday() < 5`. Sábados (`5`) y domingos (`6`) aportan `0` minutos.
   - Jornada laboral diaria: `08:00:00` a `18:00:00` (`600` minutos hábiles por jornada completa).
2. **Intersección y truncado único en segundos:**
   - Para cada día hábil comprendido en `[created_at.date(), end_time.date()]`, se definen los límites `window_start = datetime.combine(current_date, time(8, 0))` y `window_end = datetime.combine(current_date, time(18, 0))`.
   - La intersección efectiva es `effective_start = max(created_at, window_start)` y `effective_end = min(end_time, window_end)`. Si `effective_end > effective_start`, se suman `(effective_end - effective_start).total_seconds()`.
   - Los segundos se acumulan a través de todas las jornadas y se aplica `int(total_business_seconds // 60)` **una sola vez al final**. Esto evita pérdida acumulada de fracciones de minuto entre días distintos y mantiene paridad exacta con el cálculo 24/7.
3. **Persistencia de `requires_escalation` y consistencia con `resolved_at`:**
   - Se elimina `and not is_breached` de la condición de escalamiento para que todo incidente abierto que haya alcanzado o superado el `75 %` (`escalation_threshold_ratio`) mantenga `requires_escalation=True` incluso después de vencer su SLA.
   - Se exige explícitamente `incident.status != "RESOLVED" and incident.resolved_at is None` para garantizar que ningún incidente cerrado emita alertas de escalamiento ante desincronizaciones de estado.

```mermaid
flowchart TD
    A["evaluate_sla_status(incident, reference_time)"] --> B["Obtener SLARule y end_time = resolved_at or reference_time"]
    B --> C{"end_time < created_at?"}
    C -- "Sí" --> D["Lanzar ValueError"]
    C -- "No" --> E{"rule.operates_24x7?"}
    E -- "True (P0, P1)" --> F["delta_seconds = (end_time - created_at).total_seconds()<br/>elapsed_minutes = int(delta_seconds // 60)"]
    E -- "False (P2, P3)" --> G["_calculate_business_minutes(created_at, end_time)<br/>Iterar días O(D), intersectar L-V 08:00-18:00 en segundos"]
    F --> H["remaining_minutes = max_resolution - elapsed_minutes<br/>is_breached = elapsed_minutes > max_resolution"]
    G --> H
    H --> I{"status != RESOLVED<br/>AND resolved_at is None<br/>AND elapsed >= 75%?"}
    I -- "Sí" --> J["requires_escalation = True"]
    I -- "No" --> K["requires_escalation = False"]
    J --> L["Retornar SLAEvaluation"]
    K --> L
### docs/adr/003-arquitectura-hexagonal.md
# ADR-003: Adopción de Arquitectura Hexagonal (Puertos y Adaptadores) para IncidentOps

- **Estado**: Aceptado
- **Fecha**: 2026-11-24
- **Autor(es)**: Equipo de Arquitectura & SRE — IncidentOps
- **Reemplaza a**: Ninguno

---

## 1. Contexto y Problema

IncidentOps (Semana 1) concentra la lógica de negocio —triaje determinista, evaluación
de SLA y repositorio SQLite— en módulos importados directamente entre sí
(`src.models`, `src.sla_calculator`, `src.triage_rules`, `src.incident_repository`),
sin una frontera explícita entre reglas de dominio, casos de uso e infraestructura. El
roadmap (`docs/ROADMAP.md`) prevé varios canales de consumo (web y terminal, con MCP
como evolución futura) y motores de base de datos relacional intercambiables. La
decisión arquitectónica estructural y difícil de revertir es **cómo separar el núcleo
de negocio de los mecanismos de entrada y salida** para que nuevas interfaces o un
cambio de motor de persistencia no obliguen a modificar las reglas de triaje y SLA.

Restricciones vigentes: Python 3.10+, solo biblioteca estándar salvo `tiktoken`,
determinismo y pureza en el cálculo de SLA, contratos públicos actuales intactos y sin
reescritura de `src/models.py` (ADR-002).

---

## 2. Opciones Consideradas

1. **Opción A — Arquitectura en capas tradicional acoplada a FastAPI/SQLite**:
   - *Ventajas*: Estructura familiar y rápida de implementar; menos archivos y menos
     código de ensamblaje; el equipo ya domina el patrón; adecuada si solo existiera
     una interfaz web y un único motor de datos.
   - *Desventajas*: Las rutas HTTP y el acceso a SQLite conocen directamente las
     entidades y las reglas de negocio; añadir CLI, MCP o cambiar de motor de BD
     obliga a tocar la lógica de triaje/SLA; el dominio no puede probarse sin
     levantar el framework web o la base de datos; acoplamiento alto y reversión
     costosa una vez proliferan las dependencias.

2. **Opción B — Arquitectura Hexagonal (Puertos y Adaptadores)**:
   - *Ventajas*: El dominio (`src/domain/`) no depende de frameworks ni de BD; los
     casos de uso se orquestan en `src/application/` mediante `IncidentService` y
     puertos tipados con `typing.Protocol`; los adaptadores de entrada
     (`src/adapters/inbound/`: REST, CLI, futuro MCP) y de salida
     (`src/adapters/outbound/`: SQLite, futuro motor relacional) se conectan mediante
     esos puertos; permite añadir interfaces y sustituir motores de persistencia sin
     modificar el núcleo; alineada con el roadmap de multi-interfaz y contenedores.
   - *Desventajas*: Más capas, más archivos y más código de mapeo/ensamblaje;
     curva de aprendizaje para `typing.Protocol` como puertos; sobre-ingeniería
     aparente mientras solo exista una interfaz y SQLite.

---

## 3. Decisión Arquitectónica

Se adopta la **Opción B (Arquitectura Hexagonal)**. La motivación dominante del
roadmap es la multiplicidad de interfaces y la portabilidad de la persistencia;
mantener esas variantes fuera del núcleo es la decisión estructural que reduce el
costo de cambio a futuro. La dependencia apunta siempre hacia adentro: los
adaptadores dependen de la aplicación y esta del dominio, nunca al revés. El dominio
conserva las reglas de triaje y SLA sin importar REST, CLI, MCP ni el motor de BD.

```mermaid
graph TD
    subgraph Adapters_Inbound ["src/adapters/inbound/ (REST, CLI, futuro MCP)"]
        A1[Controladores REST]
        A2[Comandos CLI]
        A3[Servidor MCP futuro]
    end

    subgraph Application ["src/application/ (Casos de uso + Puertos)"]
        B1[IncidentService]
        B2[Puertos: typing.Protocol]
    end

    subgraph Domain ["src/domain/ (Entidades y reglas de negocio)"]
        C1[Incident, TriageResult, SLAEvaluation]
        C2[Reglas de triaje y cálculo de SLA]
    end

    subgraph Adapters_Outbound ["src/adapters/outbound/ (SQLite, futuro motor relacional)"]
        D1[Repositorio SQLite]
        D2[Repositorio relacional futuro]
    end

    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> B2
    B2 -.-> C1
    D1 -.-> B2
    D2 -.-> B2

    style Domain fill:#e1f5e1,stroke:#2e7d32
    style Application fill:#e3f2fd,stroke:#1565c0
    style Adapters_Inbound fill:#fff3e0,stroke:#ef6c00
    style Adapters_Outbound fill:#f3e5f5,stroke:#7b1fa2
```

---

## 4. Consecuencias y Trade-offs

- **Positivas**: Desacoplamiento de frameworks de entrada (REST/CLI/MCP) y del motor
  de persistencia; el dominio se prueba sin infraestructura; nuevas interfaces y BDs
  se añaden sin tocar las reglas de triaje/SLA; mayor portabilidad para ejecución en
  contenedores; fronteras arquitectónicas explícitas y verificables.
- **Negativas / Trade-offs**: Mayor número de capas y archivos; código adicional de
  mapeo y ensamblaje entre adaptadores, aplicación y dominio; curva de aprendizaje
  del equipo en `typing.Protocol`; complejidad inicial no amortizada hasta que aparezca
  la segunda interfaz o el segundo motor de BD.

### .opencode/skills/bdd-acceptance/SKILL.md
---
name: bdd-acceptance
description: Activar al redactar escenarios en `spec.md` o pruebas de aceptación en `tests/` para aplicar BDD estilo Dan North y su trazabilidad 1:1 con pytest.
---

# Aceptación BDD (Dan North)

## 1. Redactar escenarios en `spec.md`

Usa `Given / When / Then` con una sola regla de negocio por escenario (formato de
palabras clave de todos los `spec.md` del proyecto; el contenido sigue en español de negocio):
- **Given** el contexto inicial del negocio; **When** la acción del usuario;
  **Then** el resultado observable.
- Vocabulario ubicuo del negocio: incidente, severidad, equipo recomendado,
  clave de duplicados, justificación.
- Prohibido filtrar implementación: ni clases Python (`IncidentService`,
  `SLAEvaluation`), ni tablas SQL (`incidents`, `sla_policies`), ni rutas de
  archivo ni firmas de funciones.
- Un escenario por comportamiento; sin listas de tareas ni pasos técnicos.
- Ejemplo: *Given que el triaje evalúa el impacto real, When se envía un
  reporte con la palabra «hoy», Then la severidad es `P2` y el equipo es
  `Security-IAM`.*

## 2. Mapear 1:1 a pruebas en `tests/`

- Un escenario de `spec.md` = una función `test_bdd_*` en
  `tests/test_spec_XXX_*.py`.
- El docstring nombra el escenario y su número (p. ej. `"""Escenario 1: ..."""`).
- La prueba solo prepara datos, invoca el adaptador y asevera la salida
  observable; nunca reimplementa reglas de negocio.
- Almacenamiento aislado: usar las fixtures de `tests/conftest.py`; cada
  prueba crea su propio estado (BD en memoria o directorio temporal) y no
  comparte datos con otras.
- HTTP: `TestClient` sobre `create_app()` (FastAPI); aseverar `status_code` y
  el cuerpo JSON (`422` para entradas vacías o solo espacios).
- CLI: `CliRunner` sobre `app` (Typer); aseverar `exit_code` (`0` éxito /
  `1` error) y el JSON de `stdout`.
- Paridad REST/CLI: invocar ambos adaptadores con los mismos datos en la
  misma prueba y comparar el resultado.

Verificación: `uv run pytest -v` — toda la suite en verde antes de fusionar.

### .opencode/skills/hexagonal-architecture/SKILL.md
---
name: hexagonal-architecture
description: Activar al diseñar, planificar o revisar código en `src/` para verificar el cumplimiento de la Arquitectura Hexagonal (ADR-003): imports por capa, paridad REST/CLI y fronteras Ruff.
---

# Arquitectura Hexagonal (ADR-003)

Aplica cuando diseñes, planifiques o revises código bajo `src/`. Las dependencias apuntan
siempre hacia adentro: `adapters` → `application` → `domain`, nunca al revés.

## 1. Reglas de imports por capa

| Capa | Puede importar | No puede importar |
|---|---|---|
| `src/domain/` | Solo `stdlib` (`datetime`, `typing`, …) | frameworks, HTTP/FastAPI, BD/`sqlite3`, ORMs, `src.application`, `src.adapters`; cero imports de capas externas |
| `src/application/` | `stdlib` y `src.domain` | FastAPI, Typer, `sqlite3`, ORMs, `src.adapters` |
| `src/adapters/inbound/` | `src.application` (`IncidentService`, puertos) y `src.adapters.outbound.factory` | drivers de BD ni repositorios concretos directamente; lógica de negocio (delega en `IncidentService`) |
| `src/adapters/outbound/` | `src.application` (puertos) y `stdlib`; implementa `IncidentRepositoryPort` | `src.adapters.inbound`, frameworks HTTP/CLI |

Regla de oro: toda regla de negocio vive en `src/domain/`; los adaptadores solo traducen
entrada/salida y delegan en el caso de uso.

## 2. Paridad de adaptadores primarios

REST y CLI son dos caras del mismo caso de uso. Toda acción nueva debe invocar
`IncidentService` (p. ej. `triage_incident`) y producir el mismo resultado. No se acepta
lógica de triaje/SLA duplicada en un adaptador: si REST y CLI difieren, es un defecto.
La validación de entradas vacías vive solo en `IncidentService` (API → `422`, CLI → código `1`).

## 3. Verificación estática de fronteras (Ruff)

Configuración en `pyproject.toml`: `select = ["E4", "E7", "E9", "F", "TID"]`.
- `TID251` (`banned-api`): impide los imports prohibidos según la capa.
- `TID252` (`ban-relative-imports = "parents"`): prohíbe imports relativos hacia padres.

`ruff.toml` jerárquicos (se apilan sobre la configuración raíz):
- `src/domain/ruff.toml`: banea `fastapi`, `typer`, `sqlite3`, `sqlalchemy`, `src.application`, `src.adapters`.
- `src/application/ruff.toml`: banea `fastapi`, `typer`, `sqlite3`, `sqlalchemy`, `src.adapters`.
- `src/adapters/inbound/ruff.toml`: banea `sqlite3`, `sqlalchemy` y repositorios concretos; exige `src.adapters.outbound.factory`.

Ejecutar siempre `uv run ruff check src/`: debe pasar en verde antes de fusionar.

### specs/001-triage-endpoint-manual.md
# Especificación 001 — Triaje multi-interfaz (HTTP y CLI)

## Objetivo
Exponer el motor de triaje para su consumo inmediato desde la web y desde la terminal,
sin persistencia. Toda clasificación invoca el mismo caso de uso compartido, de modo
que el resultado sea idéntico en ambos canales.

## Contrato HTTP
- Operación: `POST /api/v1/incidents/triage`.
- Cuerpo: exactamente un identificador de incidente y el texto del reporte. Ambos son obligatorios; no se aceptan otros campos.
- Respuesta correcta: `200 OK` con el resultado del triaje directamente en el cuerpo: identificador del incidente, severidad, componente, equipo recomendado, clave de duplicados, justificación y ratio de consistencia.
- Entrada inválida: si el identificador o el texto están vacíos o contienen solo espacios, la respuesta es `422 Unprocessable Entity`.

## Contrato CLI
- Comando: `triage --incident-id ... --raw-text ...`.
- Salida correcta: el resultado del triaje en JSON por salida estándar y código de salida `0`.
- Entrada inválida: si el identificador o el texto están vacíos o contienen solo espacios, se informa del error y se devuelve código de salida `1`.

## Escenarios (BDD)

### Escenario 1 — Caída crítica de pagos por HTTP 502
- **Dado** que el servicio de triaje está disponible para consumo HTTP,
- **cuando** se envía el reporte completo: *«URGENTE: El gateway de pagos devuelve HTTP 502 Bad Gateway en todas las transacciones con tarjeta de crédito desde hace 12 minutos. Ningún comercio puede cobrar.»*,
- **entonces** la respuesta es `200 OK` con severidad `P0`, componente `payments-gateway`, equipo recomendado `Backend-Core` y clave de duplicados `payments-gateway:http-502`.

> Nota: un reporte que menciona `502` y pagos pero sin señal de indisponibilidad global no es `P0`; cae al valor por defecto `P3` (`reporting-api`, `Platform-SRE`).

### Escenario 2 — Cuenta individual bloqueada sin falso positivo de urgencia
- **Dado** que el servicio de triaje evalúa el impacto real por encima de palabras de prisa,
- **cuando** se envía el reporte de una cuenta individual bloqueada que menciona la palabra «hoy»,
- **entonces** la respuesta es `200 OK` con severidad `P2` y equipo recomendado `Security-IAM`, sin clasificarlo erróneamente como `P0`.

### Escenario 3 — Entradas vacías o con solo espacios
- **Dado** que el servicio de triaje valida que los datos de entrada no estén vacíos,
- **cuando** se envía un texto de reporte con solo espacios (`"   "`) o un identificador de incidente vacío (`""`),
- **entonces** la respuesta es `422 Unprocessable Entity` y no se realiza ninguna clasificación.

### Escenario 4 — Paridad de resultados entre CLI y HTTP
- **Dado** que la terminal puede consumir el mismo caso de uso compartido que la web,
- **cuando** se ejecuta `triage --incident-id INC-1001 --raw-text "URGENTE: El gateway de pagos devuelve HTTP 502 Bad Gateway en todas las transacciones con tarjeta de crédito desde hace 12 minutos. Ningún comercio puede cobrar."`,
- **entonces** la salida es JSON válido con severidad `P0` y equipo recomendado `Backend-Core`, y el código de salida es `0`;
- **y cuando** se ejecuta el comando con el identificador o el texto vacíos,
- **entonces** se informa del error y el código de salida es `1`.
