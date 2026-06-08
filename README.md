[README.md](https://github.com/user-attachments/files/28695251/README.md)
# 📊 채권시세 자동 체크 (GitHub Actions)

법무법인 코러스 기표진행 관리시스템용 국민주택채권 매도단가 자동 체크

## 구조

```
.github/workflows/check-bond-rate.yml  ← GitHub Actions (매일 자동 실행)
scripts/check_n6104.py                 ← n6104 API 체크 스크립트
data/bond_rate.json                    ← 최신 시세 데이터 (자동 업데이트)
```

## 설정 방법

### 1. GitHub 저장소 생성
1. https://github.com/new 에서 새 저장소 생성
2. 저장소 이름: `chorus-bond-rate` (공개 또는 비공개)
3. 이 폴더의 파일들을 모두 push

### 2. GitHub Pages 활성화 (공개 저장소인 경우)
1. Settings → Pages → Source: "Deploy from a branch"
2. Branch: main, /(root) → Save
3. 데이터 URL: `https://<username>.github.io/chorus-bond-rate/data/bond_rate.json`

### 3. GitHub Actions 권한 설정
1. Settings → Actions → General
2. Workflow permissions: "Read and write permissions" 선택
3. Save

### 4. 기표진행 시스템에 URL 입력
시스템의 관리현황 → 시세 데이터 URL에 위 GitHub Pages URL 입력

## 작동 방식

- 매일 한국시간 08:30, 09:00에 자동 실행 (월~금)
- n6104.co.kr API로 채권 매도단가 조회
- 변경되면 `data/bond_rate.json` 자동 업데이트
- 기표진행 시스템에서 이 JSON을 읽어 알림 표시

## 수동 실행

GitHub → Actions → "채권시세 체크" → "Run workflow" 클릭

## 주의사항

- n6104 서버가 데이터센터 IP를 차단할 수 있습니다
- 차단 시 `lastCheckStatus: "failed"`로 기록됩니다
- 이 경우 담당자가 수동으로 n6104 확인 후 시스템에 입력
