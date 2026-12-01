<p align="center">
  <img src="docs/brand/coineasy-logo-oct.svg" alt="CoinEasy" width="280">
</p>

# OriginTrail Korea Builder Passport · 오리진트레일 코리아 빌더 패스포트

**한국어** · **English**

오리진트레일 온체인 학습 수료증을 빌더 포트폴리오와 연결하는 공개 레퍼런스입니다.

Public reference implementation for linking OriginTrail on-chain learning credentials to builder portfolios.

[웹사이트](https://www.coineasy.xyz/) · [인사이트](https://insights.coineasy.xyz/) · [배우기](https://learn.coineasy.xyz/) · [X](https://x.com/Coiniseasy) · [텔레그램](https://t.me/coiniseasy) · [YouTube](https://www.youtube.com/@CoinEasy)

---

# OriginTrail Korea Builder Passport

[한국어](#한국어) · [English](#english)

![Builder Passport 구조 — 수료증 UAL이 Builder Passport, Project, Milestone, SHA-256 Evidence로 연결되는 Knowledge Asset 그래프](https://easyfarm-operator.netlify.app/origintrail/builder-passport-diagram.png)

## 이 폴더가 하는 일

이 폴더는 외부 파트너에게 공개 가능한 **온체인 빌더 샘플**입니다.  
프로덕션 코드와 개인키/시크릿은 들어있지 않으며, `builder_passport.py`와 샘플 입력/쿼리만 포함합니다.

### 공개 배포용 사용 규칙

- `private` 입력값으로 동작 검증 → `public` 전환은 내부 승인 후.
- 개인 식별 정보(실명, 전화, 이메일, 실제 지갑)는 placeholder만 사용.
- 내부 서비스 토큰, DB/운영 env, 인프라 키는 일절 미포함.
- 기업 제안·온보딩은 `README_PUBLIC_SHARE.md`의 메시지 템플릿을 기준으로 전달.

### 공개 1회 배포 체크리스트

1. 커밋 메시지: `chore(origintrail): add public sample toolkit`
2. 공개 브랜치/태그: `origintrail-builder-passport-public-v1`
3. 리포지토리 접근 제어: repository는 public, 이슈는 최소 3개 정도만 유지
4. README와 샘플 데이터는 placeholder 기반인지 최종 확인
5. 공개 페이지 미리보기 캡처 1장 첨부

README의 나머지 본문은 실행 가이드와 아키텍처를 계속 확인할 수 있는 핵심 문서입니다.

외부 공유용 템플릿은 `README_PUBLIC_SHARE.md`를 사용하세요.

## 한국어

온체인 수료증을 **실제 프로젝트와 검증 가능한 결과물**로 이어주는 오픈소스 레퍼런스입니다.

```text
수료증 UAL
   ↓ hasCredential / isBasedOn
가명 Builder Passport ──creator──▶ Project
             └────────creator────▶ Milestone ──sha256──▶ Evidence
```

생성되는 Knowledge Asset은 세 개입니다.

1. `Builder Passport`: 공개용 가명, 기술, 기존 수료증 UAL
2. `Project`: 저장소·라이선스·버전과 기여자
3. `Milestone`: 프로젝트 결과물 URL과 SHA-256 증거

OriginTrail DKG Node의 Essentials 플러그인은 JSON-LD Knowledge Asset 생성·조회와 SPARQL 검색을 기본 제공합니다. 공개 자산은 DKG 전체에 복제되고, 비공개 자산은 내용이 노드 밖으로 나가지 않으며 등록 증명만 공개됩니다. 따라서 이 샘플은 **private가 기본값**입니다.

- 공식 문서: [Essentials Plugin](https://docs.origintrail.io/build-a-dkg-node-ai-agent/essentials-plugin)
- 첫 KA 발행: [Basic Knowledge Asset operations](https://docs.origintrail.io/getting-started/basic-knowledge-asset-operations)
- 커스텀 MCP/REST 플러그인: [Customizing your DKG agent](https://docs.origintrail.io/build-a-dkg-node-ai-agent/customizing-your-dkg-agent)

### 웹에서 바로 생성 (설치 없음)

Python이 없어도 됩니다. 웹 생성기에서 폼만 채우면 같은 검증 규칙으로 3개의 JSON-LD를
브라우저 안에서 만들어줍니다 (업로드·서버 저장 없음, 번들 SHA-256이 이 저장소의 Python
구현과 동일하게 계산됩니다).

👉 **[Builder Passport 웹 생성기](https://easyfarm-operator.netlify.app/origintrail/passport-builder.html)**

### 1분 실행 (Python)

Python 외의 패키지는 필요하지 않습니다.

```bash
cd examples/origintrail-builder-passport
python3 builder_passport.py validate --input sample-input.json
python3 builder_passport.py build --input sample-input.json --out generated
```

결과:

```text
generated/
├── 01-builder-passport.jsonld
├── 02-project.jsonld
├── 03-milestone.jsonld
├── publish-manifest.json
└── publish-prompts.md
```

`publish-prompts.md`를 DKG Node Agent UI에 순서대로 붙여 넣으면 Essentials의 **DKG Knowledge Asset create** 도구로 발행할 수 있습니다. 발행 전에 반드시 JSON-LD와 `privacy`를 다시 확인하세요.

### 내 프로젝트로 바꾸기

`sample-input.json`에서 다음만 교체합니다.

- `actor.id`: 실명 대신 안정적인 가명 `urn:` 또는 본인이 통제하는 DID 권장
- `certificate.ual`: 기존 OriginTrail 수료증 UAL
- `project`: 프로젝트명, 저장소, 라이선스, 기술 스택
- `milestone`: 데모·감사보고서·릴리스 등 증거 URL과 실제 파일의 SHA-256
- `privacy`: 먼저 `private`로 검증한 뒤 필요할 때만 `public`

공개 발행은 `public_consent=true`가 없으면 생성 단계에서 거부됩니다. 지갑 주소까지 넣으려면 `actor.public_wallet_consent=true`가 추가로 필요합니다. 이메일, 전화번호, Telegram 식별자는 공개 번들 검증에서 차단됩니다.

### 기업 활용 예시

- 채용: “검증 가능한 AI”를 배운 빌더가 실제로 만든 프로젝트와 증거 조회
- PoC 조달: 제안사의 교육 이력 → 저장소 → 완료 마일스톤을 한 그래프로 추적
- 사내 교육: 수료증 이후 사내 프로젝트와 결과물을 연결
- AI 에이전트: 답변에 사용한 수료증·프로젝트·증거 KA를 source로 표시
- 액셀러레이터: 코호트별 프로젝트와 마일스톤을 SPARQL로 검색

검색 예시는 [`queries/`](queries/)에 있습니다.

### 안전 설계

- 개인키를 이 샘플이나 Railway에 저장하지 않습니다.
- 생성과 발행을 분리합니다. 사람이 검토한 뒤 DKG Node/MCP에서 발행합니다.
- 각 KA는 content를 가진 named root가 정확히 하나입니다.
- 다른 UAL·builder·project는 `{"@id": "..."}`로 참조만 하며 재선언하지 않습니다.
- 공개 전 직접 식별자와 동의 여부를 fail-closed로 확인합니다.
- 예시 UAL·URL은 실제 서비스나 자산이 아닌 placeholder입니다.

설계 결정과 대안은 [ADR-001](ADR-001-linked-builder-passport.md)에 기록했습니다.

### 라이선스

이 예제 디렉터리는 [MIT License](LICENSE)로 제공됩니다. OriginTrail 명칭과 상표에 대한 권리를 부여하는 것은 아닙니다.

## English

This reference implementation turns an existing on-chain learning credential into a reusable, verifiable portfolio:

- a pseudonymous person or organization passport;
- a software project linked to the passport and credential; and
- an immutable milestone linked to an evidence URL and SHA-256 digest.

It uses only Python's standard library. Generation and publication are intentionally separated: inspect the JSON-LD first, then publish it through the DKG Node Essentials plugin using the generated Agent prompts or an authorized MCP client.

### Quick start

```bash
cd examples/origintrail-builder-passport
python3 builder_passport.py validate --input sample-input.json
python3 builder_passport.py build --input sample-input.json --out generated
```

The default privacy mode is `private`. Set `privacy` to `public` only after reviewing every field and setting `public_consent` to `true`. A public wallet requires the separate `public_wallet_consent` flag.

### Why three assets?

A certificate should remain a credential, not become a mutable project database. Small linked assets let multiple projects reuse the same credential and let future milestones reference a project without copying personal or educational data. Every generated asset owns one named root; all cross-asset links are reference-only `@id` objects.

Use the included SPARQL queries to discover builders by skill or trace a project back to its credential and milestone evidence.

This is a community reference implementation, not an official OriginTrail SDK or endorsement.
