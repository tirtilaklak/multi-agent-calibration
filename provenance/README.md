# What was fixed, and when

FreeTSA returned an RFC 3161 timestamp at 2026-12-30 03:52:37 UTC for the digest of freeze.txt. Verify from this folder with a current OpenSSL installation.

```sh
openssl ts -verify -data freeze.txt -in timestamp.tsr -CAfile tsaCA.pem
openssl ts -reply -in timestamp.tsr -text
shasum -a 256 ../PROTOCOL.md questions.txt
```

Compare the two digests to lines one and two. The third commits to an earlier private literature archive, omitted here. The paths describe the original files before packaging. The certificate is the issuer's public root from [FreeTSA](https://freetsa.org/files/cacert.pem). Obtain it independently and inspect trust before relying on the stamp. It dates an analysis plan and digests, not authorship or priority. No raw materials were sent to the timestamp service. The plan documents prior exposure to the published data. The questions concern a separate discovery check.
