# 障害ログ（自動記録）

CIが落ちるたびにこの表へ1行追記される（`if: failure()` ステップ）。**手で消さない**。

**なぜ台帳に残すか**: 2026-08-19の青果リーグの失敗を「CI未発火」と誤診し、ローカル実行で結果だけ埋めた結果、真因（matplotlib未導入）が4日間隠れていた。**手で作った成果物は故障を覆い隠す**。落ちた事実そのものを資産として残す。

| 発生(UTC) | ワークフロー | 実行ログ | 状態 |
|---|---|---|---|
| 2026-08-19T05:34Z | exp02 veg forward weekly | [run](https://github.com/hsumiyoshi/lab/actions/runs/32219960903) | 解決（matplotlib未導入→requirements.txtへ集約 2026-08-23） |
| 2026-08-21T22:20Z | submit picks（strategies側） | — | 解決（Open-Meteo 429→気象CSVのgit追跡＋長時間バックオフ） |
| 2026-08-23T09:41Z | exp10 global disaster league | [run](https://github.com/hsumiyoshi/lab/actions/runs/32631678717) | 解決（新リーグのdata/がgitignore＋NASAへIPv6到達不能） |
| 2026-08-23T22:18Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/32670176818) | 解決（提出は成功したがpushが他CIと衝突して弾かれた→全CIのpushを再試行つきに 2026-08-24） |
| 2026-08-24T05:31Z | exp01 forward daily | [run](https://github.com/hsumiyoshi/lab/actions/runs/32693162667) | 解決（コンテナ巻き戻し時のファイルコピー運用がforward.pyを8/13以前へ巻き戻していた 2026-08-24） |
| 2026-09-06T23:25Z | exp10 global disaster league | [run](https://github.com/hsumiyoshi/lab/actions/runs/34066717370) | 解決（一過性。翌日から毎日成功し、直近30日は30/30（無停止率 2026-10-28）。2026-11-03 の点検で確認） |
| 2026-10-22T13:43Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/39789337325) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-22T22:47Z | collector/tohan_books | — | 解決（一過性。10/27 の週は10件取れた。2026-11-03 の点検で確認） |
| 2026-10-23T00:23Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/39877755007) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-23T09:27Z | collector/tohan_books | — | 解決（一過性。10/27 の週は10件取れた。2026-11-03 の点検で確認） |
| 2026-10-23T13:20Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/39960328977) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-23T22:21Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-24T00:15Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/40044040245) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-24T09:22Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-24T12:37Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/40094690396) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-24T21:38Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-24T23:58Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/40144874416) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-25T09:04Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-25T13:08Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/40196276641) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-25T22:09Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-25T23:47Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/40246337940) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-26T08:56Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-26T15:07Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/40346163192) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-27T00:08Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-27T01:06Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/40430578287) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-27T10:16Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-27T14:22Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/40520448863) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-27T23:23Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-28T00:57Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/40612090603) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-28T10:01Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-28T15:03Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/40711985124) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-29T00:03Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-29T01:31Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/40800926398) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-29T10:38Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-29T15:10Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/40898872980) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-30T00:11Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-30T01:31Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/40986373254) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-30T10:41Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-30T14:59Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/41076568666) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-31T00:00Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-31T01:24Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/41155230619) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-31T10:26Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-31T14:28Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/41210288468) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-10-31T23:29Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-11-01T00:40Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/41257774188) | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-11-01T09:47Z | collector/kyuden_curtail | — | 解決（九電の保守で見通しが一時ページへ移った→予備のページを読む 2026-11-01 2c6cca5・712ac6f） |
| 2026-11-18T13:24Z | exp01 forward daily | [run](https://github.com/hsumiyoshi/lab/actions/runs/44312112104) | 解決（Open-Meteo の live予報で通信の時間切れ→取れない日は予報なしで続ける 2026-11-19 8a82a69） |
| 2026-11-18T13:44Z | exp02 veg forward weekly | [run](https://github.com/hsumiyoshi/lab/actions/runs/44316222528) | 解決（ベジ探の検索がブラウザでも404になるサイト側の故障→取れない月は持っている行で続ける 2026-11-19 3a142a4） |
| 2026-11-19T17:20Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/44576004086) | 解決（九電のページが応答せず通信の時間切れ。同じ時刻に collector の kyuden_curtail も時間切れ→時間切れでも一時ページと試し直しを使い、朝の提出の回でも前の日の発表を読み直す。採点は前の日の発表の値だけで付ける 2026-11-20 85841ea・a000fc7。11/20 13:36 JST に、日本の中からも開かないと分かった＝九電のサイトの障害。11/20 16:41 JST に九電が戻り、手で動かした2つの回が成功した。ただし、その時点のページは 11/18 17:00 の発表のままで、11/19 17:00 の発表は取れなかった。11/20 は採点しない日になる） |
| 2026-12-17T15:11Z | exp08 curtailment league | [run](https://github.com/hsumiyoshi/lab/actions/runs/50082848572) | 解決（九電のページが約4分の試し直しの間、応答しなかった。12/17 17:00 の発表は、翌朝の回の読み直しで取れていて、欠けは無い。2027-01-01 に、1回の時間切れでは落とさず次の回で読み直し、2日続けて取れない時だけ落とすように直した） |
| 2026-12-18T01:18Z | exp10 global disaster league | [run](https://github.com/hsumiyoshi/lab/actions/runs/50199577857) | 解決（GDACS の RSS が約3分つながらず、試し直しが尽きた。12/18 も同じ→試し直しを約20分に延ばし、それでも取れない日は持っている履歴で提出だけを続け、採点は次に取れた回に回す。最後に取れてから3日を超えたら落として知らせる 2026-12-21） |
| 2026-12-21T01:00Z | exp10 global disaster league | [run](https://github.com/hsumiyoshi/lab/actions/runs/50704159225) | 解決（GDACS の RSS が約3分つながらず、試し直しが尽きた。12/18 も同じ→試し直しを約20分に延ばし、それでも取れない日は持っている履歴で提出だけを続け、採点は次に取れた回に回す。最後に取れてから3日を超えたら落として知らせる 2026-12-21） |
