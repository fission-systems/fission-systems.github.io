#!/usr/bin/env python3
"""Build the landing page in en/ko/ja/zh-CN from one English template.

Usage: build_i18n.py <template.html> <site_dir>
Writes <site_dir>/index.html (en) and <site_dir>/<lang>/index.html.
Every replacement must match exactly once, so a template edit that breaks a
translation fails loudly instead of leaving English behind.
"""
import sys
from pathlib import Path

LANGS = [("en", "English", "/"), ("ko", "한국어", "/ko/"), ("ja", "日本語", "/ja/"), ("zh-CN", "简体中文", "/zh-CN/")]
SITE = "https://fission-systems.dev"

# (English fragment, ko, ja, zh-CN)
T = [
 ("<title>Fission — a decompiler CLI for agents</title>",
  "<title>Fission — 에이전트를 위한 디컴파일러 CLI</title>",
  "<title>Fission — エージェントのための逆コンパイラ CLI</title>",
  "<title>Fission — 为智能体打造的反编译器 CLI</title>"),
 ('<meta name="description" content="Fission decompiles ELF, PE and Mach-O binaries to C. A Rust CLI with a versioned JSON contract for AI agents and scripts, and a verify command that checks the output by execution.">',
  '<meta name="description" content="Fission은 ELF, PE, Mach-O 바이너리를 C로 디컴파일합니다. AI 에이전트와 스크립트를 위한 버전 관리 JSON 계약을 갖춘 Rust CLI이며, verify 명령이 출력을 실행해 확인합니다.">',
  '<meta name="description" content="Fission は ELF・PE・Mach-O バイナリを C に逆コンパイルします。AI エージェントとスクリプト向けのバージョン管理された JSON 契約を備えた Rust CLI で、verify コマンドが出力を実行して確かめます。">',
  '<meta name="description" content="Fission 将 ELF、PE 和 Mach-O 二进制反编译为 C。它是一个 Rust CLI,为 AI 智能体和脚本提供带版本的 JSON 契约,verify 命令通过执行来检验输出。">'),
 ('<meta property="og:title" content="Fission — a decompiler CLI for agents">',
  '<meta property="og:title" content="Fission — 에이전트를 위한 디컴파일러 CLI">',
  '<meta property="og:title" content="Fission — エージェントのための逆コンパイラ CLI">',
  '<meta property="og:title" content="Fission — 为智能体打造的反编译器 CLI">'),
 ('<meta property="og:description" content="ELF, PE and Mach-O to C. JSON contract, typed exit codes, and emulator-checked output. Rust, Apache-2.0.">',
  '<meta property="og:description" content="ELF, PE, Mach-O를 C로. JSON 계약, 타입이 있는 종료 코드, 에뮬레이터로 확인하는 출력. Rust, Apache-2.0.">',
  '<meta property="og:description" content="ELF・PE・Mach-O を C へ。JSON 契約、型付き終了コード、エミュレータで確かめた出力。Rust、Apache-2.0。">',
  '<meta property="og:description" content="ELF、PE、Mach-O 转为 C。JSON 契约、带类型的退出码、经模拟器检验的输出。Rust,Apache-2.0。">'),
 ("<h1>A decompiler CLI built for agents and scripts.</h1>",
  "<h1>에이전트와 스크립트를 위해 만든 디컴파일러 CLI.</h1>",
  "<h1>エージェントとスクリプトのための逆コンパイラ CLI。</h1>",
  "<h1>为智能体和脚本打造的反编译器 CLI。</h1>"),
 ('<p class="lede">Fission turns ELF, PE and Mach-O binaries into C. Every command speaks a versioned JSON contract, and <code>verify</code> checks the output by running it next to the original machine code.</p>',
  '<p class="lede">Fission은 ELF, PE, Mach-O 바이너리를 C로 바꿉니다. 모든 명령이 버전 관리되는 JSON 계약으로 답하고, <code>verify</code>는 출력을 원래 기계어와 나란히 실행해 확인합니다.</p>',
  '<p class="lede">Fission は ELF・PE・Mach-O バイナリを C に変換します。すべてのコマンドがバージョン管理された JSON 契約で応答し、<code>verify</code> は出力を元の機械語と並べて実行して確かめます。</p>',
  '<p class="lede">Fission 将 ELF、PE 和 Mach-O 二进制转换为 C。每条命令都以带版本的 JSON 契约应答,<code>verify</code> 会把输出与原始机器码并排运行来检验。</p>'),
 ('<button class="copy" type="button" data-copy="cmd">Copy</button>',
  '<button class="copy" type="button" data-copy="cmd" data-done="복사됨">복사</button>',
  '<button class="copy" type="button" data-copy="cmd" data-done="コピーしました">コピー</button>',
  '<button class="copy" type="button" data-copy="cmd" data-done="已复制">复制</button>'),
 (">Every way to install: Scoop, deb, rpm, Nix, Cargo, CI, editors, agents</a>",
  ">모든 설치 방법: Scoop, deb, rpm, Nix, Cargo, CI, 에디터, 에이전트</a>",
  ">すべてのインストール方法: Scoop、deb、rpm、Nix、Cargo、CI、エディター、エージェント</a>",
  ">全部安装方式:Scoop、deb、rpm、Nix、Cargo、CI、编辑器、智能体</a>"),
 (">Latest release</a>", ">최신 릴리스</a>", ">最新リリース</a>", ">最新版本</a>"),
 (">Release notes</a>", ">릴리스 노트</a>", ">リリースノート</a>", ">发行说明</a>"),
 ('aria-label="fission_cli listing functions, decompiling a switch next to its source, the same call through the JSON contract, and verify checking the result"',
  'aria-label="fission_cli가 함수를 나열하고, switch 문을 소스와 나란히 디컴파일하고, 같은 호출을 JSON 계약으로 보내고, verify로 결과를 확인하는 화면"',
  'aria-label="fission_cli が関数を一覧し、switch をソースと並べて逆コンパイルし、同じ呼び出しを JSON 契約で行い、verify で結果を確かめる様子"',
  'aria-label="fission_cli 列出函数、将 switch 与源码并排反编译、通过 JSON 契约发出同一调用,并用 verify 检验结果"'),
 ('<p class="caption">Real output of the current CLI on a small x86-64 Linux sample, captured by a script. Nothing is retyped.</p>',
  '<p class="caption">작은 x86-64 Linux 샘플에 현재 CLI를 실행한 실제 출력이며, 스크립트로 캡처했습니다. 다시 입력한 부분은 없습니다.</p>',
  '<p class="caption">小さな x86-64 Linux サンプルに現在の CLI を実行した実際の出力で、スクリプトで記録しました。打ち直した箇所はありません。</p>',
  '<p class="caption">当前 CLI 在一个小型 x86-64 Linux 样本上的真实输出,由脚本捕获,没有任何重新输入。</p>'),
 ("<h2>What is different</h2>", "<h2>무엇이 다른가</h2>", "<h2>何が違うのか</h2>", "<h2>有何不同</h2>"),
 ("<h3>Command line first</h3>", "<h3>명령줄이 중심</h3>", "<h3>コマンドライン中心</h3>", "<h3>以命令行为中心</h3>"),
 ("<p>The command line is the main interface. <code>--contract v1 --json</code> gives one JSON envelope and a typed exit code; <code>fission_cli schema</code> prints its JSON Schema and <code>fission_cli skill</code> a usage guide for agents.</p>",
  "<p>명령줄이 주 인터페이스입니다. <code>--contract v1 --json</code>은 JSON 봉투 하나와 타입이 있는 종료 코드를 돌려주고, <code>fission_cli schema</code>는 그 JSON Schema를, <code>fission_cli skill</code>은 에이전트용 사용 안내를 출력합니다.</p>",
  "<p>コマンドラインが主なインターフェースです。<code>--contract v1 --json</code> は JSON エンベロープ 1 つと型付きの終了コードを返し、<code>fission_cli schema</code> はその JSON Schema を、<code>fission_cli skill</code> はエージェント向けの使い方ガイドを出力します。</p>",
  "<p>命令行是主要界面。<code>--contract v1 --json</code> 返回一个 JSON 信封和带类型的退出码;<code>fission_cli schema</code> 输出其 JSON Schema,<code>fission_cli skill</code> 输出面向智能体的使用指南。</p>"),
 ("<h3>Checked by execution</h3>", "<h3>실행으로 확인</h3>", "<h3>実行で確かめる</h3>", "<h3>用执行来检验</h3>"),
 ("<p><code>fission_cli verify</code> interprets the decompiled function and runs the original machine code in Fission's own emulator on the same inputs, then compares return values, calls and stores. It reports Equivalent or Diverged.</p>",
  "<p><code>fission_cli verify</code>는 같은 입력으로 디컴파일된 함수를 해석 실행하고 원래 기계어를 Fission 자체 에뮬레이터에서 실행한 뒤, 반환값, 호출, 메모리 쓰기를 비교합니다. 결과는 Equivalent 또는 Diverged입니다.</p>",
  "<p><code>fission_cli verify</code> は同じ入力で逆コンパイルした関数を解釈実行し、元の機械語を Fission 自身のエミュレータで実行して、戻り値・呼び出し・メモリ書き込みを比較します。結果は Equivalent か Diverged です。</p>",
  "<p><code>fission_cli verify</code> 用相同的输入解释执行反编译出的函数,并在 Fission 自己的模拟器中运行原始机器码,然后比较返回值、调用和内存写入。结果为 Equivalent 或 Diverged。</p>"),
 ("<h3>Its own Rust pipeline</h3>", "<h3>자체 Rust 파이프라인</h3>", "<h3>独自の Rust パイプライン</h3>", "<h3>自己的 Rust 流水线</h3>"),
 ("<p>Machine code is lifted with Ghidra's Sleigh processor specifications, read as data. The IR, type recovery, structuring and C output are Fission's own Rust code. It never runs Ghidra.</p>",
  "<p>기계어는 Ghidra의 Sleigh 프로세서 명세를 데이터로 읽어 lift합니다. IR, 타입 복원, 구조화, C 출력은 Fission 자체의 Rust 코드입니다. Ghidra를 실행하지 않습니다.</p>",
  "<p>機械語は Ghidra の Sleigh プロセッサ仕様をデータとして読み込んで lift します。IR、型復元、構造化、C 出力は Fission 自身の Rust コードです。Ghidra は実行しません。</p>",
  "<p>机器码通过把 Ghidra 的 Sleigh 处理器规范作为数据读取来进行 lift。IR、类型恢复、结构化和 C 输出都是 Fission 自己的 Rust 代码。它从不运行 Ghidra。</p>"),
 ("<h2>For agents</h2>", "<h2>에이전트를 위해</h2>", "<h2>エージェントのために</h2>", "<h2>面向智能体</h2>"),
 ("<p>One call in, one JSON document out. Exit codes say what happened without parsing text: 0 ok, 1 failed, 2 usage, 3 input, 4 partial, 5 timeout, 6 environment, 70 internal.</p>",
  "<p>호출 하나에 JSON 문서 하나. 텍스트를 파싱하지 않아도 종료 코드로 결과를 알 수 있습니다: 0 성공, 1 실패, 2 사용법, 3 입력, 4 부분 성공, 5 시간 초과, 6 환경, 70 내부 오류.</p>",
  "<p>1 回の呼び出しに JSON ドキュメント 1 つ。テキストを解析しなくても終了コードで結果がわかります: 0 成功、1 失敗、2 使い方、3 入力、4 部分的、5 タイムアウト、6 環境、70 内部エラー。</p>",
  "<p>一次调用,一个 JSON 文档。无需解析文本,退出码就能说明结果:0 成功、1 失败、2 用法、3 输入、4 部分完成、5 超时、6 环境、70 内部错误。</p>"),
 ("<p>Point an agent at <code>fission_cli skill</code> and it has the usage guide that ships with the binary it is calling, so the guide never drifts from the tool.</p>",
  "<p>에이전트에게 <code>fission_cli skill</code>을 알려주면, 지금 호출하는 바이너리에 함께 들어 있는 사용 안내를 받습니다. 그래서 안내가 도구와 어긋나지 않습니다.</p>",
  "<p>エージェントに <code>fission_cli skill</code> を教えれば、呼び出すバイナリに同梱された使い方ガイドが手に入ります。ガイドがツールとずれることはありません。</p>",
  "<p>让智能体调用 <code>fission_cli skill</code>,它就能拿到随所调用的二进制一起发布的使用指南,因此指南永远不会与工具脱节。</p>"),
 ('<span class="c"># decompile one function as JSON</span>', '<span class="c"># 함수 하나를 JSON으로 디컴파일</span>', '<span class="c"># 関数を 1 つ JSON で逆コンパイル</span>', '<span class="c"># 以 JSON 反编译一个函数</span>'),
 ('<span class="c"># check the result by execution</span>', '<span class="c"># 실행으로 결과 확인</span>', '<span class="c"># 実行で結果を確かめる</span>', '<span class="c"># 通过执行检验结果</span>'),
 ('<span class="c"># the contract and error codes</span>', '<span class="c"># 계약과 오류 코드</span>', '<span class="c"># 契約とエラーコード</span>', '<span class="c"># 契约与错误码</span>'),
 ("<h2>What it reads</h2>", "<h2>읽을 수 있는 것</h2>", "<h2>読み込めるもの</h2>", "<h2>能读取什么</h2>"),
 ("<tr><td>Formats</td><td>ELF, PE, Mach-O, and raw images such as firmware or shellcode with <code>--language</code> and <code>--base</code>.</td></tr>",
  "<tr><td>형식</td><td>ELF, PE, Mach-O, 그리고 <code>--language</code>와 <code>--base</code>를 주면 펌웨어나 셸코드 같은 raw 이미지.</td></tr>",
  "<tr><td>形式</td><td>ELF、PE、Mach-O、そして <code>--language</code> と <code>--base</code> を指定すればファームウェアやシェルコードなどの raw イメージ。</td></tr>",
  "<tr><td>格式</td><td>ELF、PE、Mach-O,以及配合 <code>--language</code> 和 <code>--base</code> 的固件、shellcode 等原始镜像。</td></tr>"),
 ("<tr><td>Tested</td><td>ELF x86-64, x86-32 and ARM32; PE x64 and x86. AArch64 is in the FreshBench corpus. Other architectures that Sleigh describes are best-effort.</td></tr>",
  "<tr><td>테스트됨</td><td>ELF x86-64, x86-32, ARM32; PE x64, x86. AArch64는 FreshBench 코퍼스에 포함됩니다. Sleigh가 기술하는 다른 아키텍처는 최선 노력 수준입니다.</td></tr>",
  "<tr><td>テスト済み</td><td>ELF x86-64・x86-32・ARM32、PE x64・x86。AArch64 は FreshBench コーパスに含まれます。Sleigh が記述するその他のアーキテクチャはベストエフォートです。</td></tr>",
  "<tr><td>已测试</td><td>ELF x86-64、x86-32 和 ARM32;PE x64 和 x86。AArch64 在 FreshBench 语料中。Sleigh 描述的其他架构为尽力支持。</td></tr>"),
 ("<tr><td>Also in the CLI</td><td>Disassembly, cross-references, call graphs, patching, scripting, an emulator sandbox and a debugger.</td></tr>",
  "<tr><td>CLI의 다른 기능</td><td>디스어셈블리, 상호 참조, 호출 그래프, 패치, 스크립팅, 에뮬레이터 샌드박스, 디버거.</td></tr>",
  "<tr><td>CLI のその他の機能</td><td>逆アセンブル、相互参照、コールグラフ、パッチ、スクリプト、エミュレータサンドボックス、デバッガ。</td></tr>",
  "<tr><td>CLI 的其他功能</td><td>反汇编、交叉引用、调用图、补丁、脚本、模拟器沙箱和调试器。</td></tr>"),
 ("<tr><td>Runs on</td><td>Linux x86-64 and arm64, macOS Apple silicon and Intel, Windows x64, Android arm64 (Termux).</td></tr>",
  "<tr><td>실행 환경</td><td>Linux x86-64·arm64, macOS Apple silicon·Intel, Windows x64, Android arm64(Termux).</td></tr>",
  "<tr><td>動作環境</td><td>Linux x86-64・arm64、macOS Apple silicon・Intel、Windows x64、Android arm64(Termux)。</td></tr>",
  "<tr><td>运行平台</td><td>Linux x86-64 和 arm64、macOS Apple silicon 和 Intel、Windows x64、Android arm64(Termux)。</td></tr>"),
 ("<tr><td>License</td><td>Apache-2.0. Every release asset has a SHA-256 and signed build provenance.</td></tr>",
  "<tr><td>라이선스</td><td>Apache-2.0. 모든 릴리스 파일에 SHA-256과 서명된 빌드 출처 증명이 있습니다.</td></tr>",
  "<tr><td>ライセンス</td><td>Apache-2.0。すべてのリリースファイルに SHA-256 と署名付きのビルド来歴があります。</td></tr>",
  "<tr><td>许可证</td><td>Apache-2.0。每个发布文件都附有 SHA-256 和签名的构建来源证明。</td></tr>"),
 ("<h2>How it is measured</h2>", "<h2>어떻게 측정하는가</h2>", "<h2>どう計測するか</h2>", "<h2>如何评测</h2>"),
 ('<p>Output quality is measured on <a href="https://bench.fission-systems.dev/">FreshBench</a>, a corpus of C projects that no decompiler was tuned on. Correctness is measured separately, by execution, never by similarity to another decompiler.</p>',
  '<p>출력 품질은 어떤 디컴파일러도 맞춰 튜닝된 적 없는 C 프로젝트 코퍼스인 <a href="https://bench.fission-systems.dev/">FreshBench</a>에서 측정합니다. 정확성은 따로, 실행으로 측정하며, 다른 디컴파일러와 얼마나 비슷한지로 판단하지 않습니다.</p>',
  '<p>出力の品質は、どの逆コンパイラもチューニングに使っていない C プロジェクトのコーパス <a href="https://bench.fission-systems.dev/">FreshBench</a> で計測します。正しさは別途、実行によって計測し、他の逆コンパイラとの類似度では判断しません。</p>',
  '<p>输出质量在 <a href="https://bench.fission-systems.dev/">FreshBench</a> 上评测,这是一个没有任何反编译器针对其调优过的 C 项目语料。正确性另行通过执行来衡量,从不以与其他反编译器的相似度来判断。</p>'),
 ("<h2>Help wanted</h2>", "<h2>도움을 구합니다</h2>", "<h2>協力をお願いします</h2>", "<h2>欢迎参与</h2>"),
 ('<li>A binary and an address where the output is wrong or hard to read is the most useful <a href="https://github.com/fission-systems/Fission/issues">issue</a>.</li>',
  '<li>출력이 틀렸거나 읽기 어려운 바이너리와 주소를 담은 <a href="https://github.com/fission-systems/Fission/issues">이슈</a>가 가장 큰 도움이 됩니다.</li>',
  '<li>出力が間違っている、または読みにくいバイナリとアドレスを添えた <a href="https://github.com/fission-systems/Fission/issues">Issue</a> が最も役に立ちます。</li>',
  '<li>最有用的是附上输出有误或难以阅读的二进制和地址的 <a href="https://github.com/fission-systems/Fission/issues">issue</a>。</li>'),
 ('<li>Questions and ideas go to <a href="https://github.com/fission-systems/Fission/discussions">Discussions</a>; quick questions and chat to <a href="https://discord.gg/grDMvFfDRx">Discord</a>.</li>',
  '<li>질문과 아이디어는 <a href="https://github.com/fission-systems/Fission/discussions">Discussions</a>에, 가벼운 질문과 대화는 <a href="https://discord.gg/grDMvFfDRx">Discord</a>에 남겨 주세요.</li>',
  '<li>質問やアイデアは <a href="https://github.com/fission-systems/Fission/discussions">Discussions</a> へ、気軽な質問や雑談は <a href="https://discord.gg/grDMvFfDRx">Discord</a> へどうぞ。</li>',
  '<li>问题和想法请发到 <a href="https://github.com/fission-systems/Fission/discussions">Discussions</a>，简短的问题和闲聊可以来 <a href="https://discord.gg/grDMvFfDRx">Discord</a>。</li>'),
 ('<li>Contributions start at <a href="https://github.com/fission-systems/Fission/blob/main/CONTRIBUTING.md">CONTRIBUTING.md</a>.</li>',
  '<li>기여는 <a href="https://github.com/fission-systems/Fission/blob/main/CONTRIBUTING.md">CONTRIBUTING.md</a>에서 시작하세요.</li>',
  '<li>コントリビュートは <a href="https://github.com/fission-systems/Fission/blob/main/CONTRIBUTING.md">CONTRIBUTING.md</a> から始めてください。</li>',
  '<li>贡献请从 <a href="https://github.com/fission-systems/Fission/blob/main/CONTRIBUTING.md">CONTRIBUTING.md</a> 开始。</li>'),
 ('<li>To support the work, become a patron on <a href="https://www.patreon.com/c/Fissionsystem">Patreon</a>. Everything stays free and open source either way.</li>',
  '<li>후원은 <a href="https://www.patreon.com/c/Fissionsystem">Patreon</a>에서 받습니다. 후원과 관계없이 모든 기능은 무료이고 오픈 소스로 남습니다.</li>',
  '<li>支援は <a href="https://www.patreon.com/c/Fissionsystem">Patreon</a> で受け付けています。支援の有無にかかわらず、すべて無料のオープンソースのままです。</li>',
  '<li>可以在 <a href="https://www.patreon.com/c/Fissionsystem">Patreon</a> 上支持这项工作；无论是否支持，所有内容都免费并保持开源。</li>'),
 ('>Docs</a>', '>문서</a>', '>ドキュメント</a>', '>文档</a>'),
 ('>Blog</a>', '>블로그</a>', '>ブログ</a>', '>博客</a>'),
 ('>Install</a>', '>설치</a>', '>インストール</a>', '>安装</a>'),
 ('>Ecosystem</a>', '>생태계</a>', '>エコシステム</a>', '>生态系统</a>'),
]

NAV_OLD = '      <a href="https://docs.fission-systems.dev/" class="hide-sm">Docs</a>\n'
NAV_NEW = ('      <a href="https://studio.fission-systems.dev/" class="hide-sm">Studio</a>\n'
           '      <a href="/install/">Install</a>\n' + NAV_OLD)

SWITCH_CSS = ".langs{display:flex;gap:12px;flex-wrap:wrap}.langs a{text-decoration:none}.langs a[aria-current]{color:var(--fg);font-weight:500}\n"


def once(s, a, b):
    n = s.count(a)
    if n < 1:
        raise SystemExit(f"not found: {a[:70]!r}")
    return s.replace(a, b)


def main():
    tpl = Path(sys.argv[1]).read_text(encoding="utf-8")
    out = Path(sys.argv[2])
    # structural edits shared by every language
    tpl = once(tpl, NAV_OLD, NAV_NEW)
    tpl = once(tpl, "<h3>No GUI, on purpose</h3>", "<h3>Command line first</h3>")
    tpl = once(tpl, "<p>The command line is the whole product. <code>", "<p>The command line is the main interface. <code>")
    tpl = once(tpl, "footer{", SWITCH_CSS + "footer{")
    # one canonical per language page (each is its own original, not a duplicate of English)
    tpl = once(tpl, '<link rel="icon"', '<link rel="canonical" href="{CANONICAL}">\n<link rel="icon"')
    alt = "".join(f'<link rel="alternate" hreflang="{c}" href="{SITE}{p}">\n' for c, _, p in LANGS)
    alt += f'<link rel="alternate" hreflang="x-default" href="{SITE}/">\n'
    tpl = once(tpl, '<link rel="icon"', alt + '<link rel="icon"')
    tpl = once(tpl, "b.textContent='Copied'", "b.textContent=b.dataset.done||'Copied'")
    tpl = once(tpl, "b.textContent='Copy'},1400)", "b.textContent=orig},1400)")
    tpl = once(tpl, "var t=document.getElementById(b.dataset.copy).textContent;", "var t=document.getElementById(b.dataset.copy).textContent,orig=b.textContent;")
    for i, (code, label, path) in enumerate(LANGS):
        s = tpl
        if code != "en":
            for row in T:
                s = once(s, row[0], row[i])
            s = s.replace('src="assets/', 'src="../assets/').replace('poster="assets/', 'poster="../assets/').replace('href="assets/', 'href="../assets/')
            s = once(s, '<html lang="en">', f'<html lang="{code}">')
            s = once(s, f'<meta property="og:url" content="{SITE}/">', f'<meta property="og:url" content="{SITE}{path}">')
        s = once(s, '{CANONICAL}', f'{SITE}{path}')
        links = " ".join(
            (f'<a href="{p}" aria-current="page">{l}</a>' if c == code else f'<a href="{p}" hreflang="{c}" lang="{c}">{l}</a>')
            for c, l, p in LANGS)
        s = once(s, "  </footer>", f'    <span class="langs">{links}</span>\n  </footer>')
        dest = out / ("index.html" if code == "en" else f"{code}/index.html")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(s, encoding="utf-8")
        print("wrote", dest)


if __name__ == "__main__":
    main()
