# 날씨 검색 웹 페이지

사용자가 도시나 지역 이름을 입력하면 Open-Meteo API에서 오늘의 시간별 날씨를 가져와 현재 날씨, 기온 그래프, 상세 예보를 보여주는 Flask 웹 앱입니다.

## 준비 사항

- Python 3.10 이상
- 인터넷 연결

## 설치 및 실행

PowerShell에서 프로젝트 폴더로 이동한 뒤 다음 명령을 실행합니다.

```powershell
python -m pip install -r requirements.txt
python app.py
```

웹 브라우저에서 아래 주소를 엽니다.

```text
http://127.0.0.1:5000
```

검색창에 `서울`, `부산`, `Tokyo`처럼 도시 이름을 입력하면 해당 위치의 오늘 날씨가 표시됩니다. 서버를 종료하려면 실행 중인 터미널에서 `Ctrl+C`를 누릅니다.

## Vercel 배포

이 프로젝트는 루트의 `app.py`를 Vercel이 Flask 앱으로 자동 감지하도록 구성되어 있습니다. 별도의 빌드 명령이나 환경 변수는 필요하지 않습니다.

### Git 저장소 연결

1. 프로젝트를 GitHub, GitLab 또는 Bitbucket 저장소에 올립니다.
2. Vercel 대시보드에서 **Add New → Project**를 선택합니다.
3. 저장소를 가져온 뒤 Framework Preset은 자동 감지 상태로 둡니다.
4. Build Command와 Output Directory는 비워 두고 **Deploy**를 누릅니다.

### Vercel CLI 사용

Vercel CLI 48.2.10 이상을 설치한 뒤 프로젝트 루트에서 실행합니다.

```powershell
npm.cmd install -g vercel
vercel.cmd
```

프로덕션 배포는 다음 명령을 사용합니다.

```powershell
vercel.cmd --prod
```

배포 전 Vercel 환경을 로컬에서 확인하려면 다음과 같이 실행합니다.

```powershell
vercel.cmd dev
```

PowerShell 실행 정책에서 npm 스크립트 실행이 허용된 환경이라면 `.cmd`를 생략해도 됩니다.

### Vercel 설정

- Python 런타임: 3.12 (`.python-version`)
- 실행 리전: 서울 `icn1` (`vercel.json`)
- 정적 CSS: `public/` 폴더에서 Vercel CDN으로 제공
- Matplotlib 캐시: 서버리스에서 쓰기 가능한 임시 폴더 사용
- API 키: 필요 없음

## 주요 파일

- `app.py`: Flask 서버와 화면용 데이터 구성
- `open_meteo_today.py`: 위치 검색 및 Open-Meteo 날씨 조회
- `plot_today_temperature.py`: Matplotlib 기온 그래프 생성
- `templates/index.html`: 웹 페이지 구조
- `public/style.css`: Vercel CDN과 로컬 Flask가 제공하는 반응형 화면 스타일
- `vercel.json`: Vercel 배포 설정

## 참고

Open-Meteo의 무료 API를 사용하므로 별도의 API 키가 필요하지 않습니다. 날씨와 위치 검색을 위해 실행 중 인터넷 연결이 필요합니다.
