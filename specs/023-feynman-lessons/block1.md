# Blocco 1 — scelte (T020, T044)

Regola (research R9): per ogni argomento 5 domande (7 per msg, s3, sec, iam, edge, db), prima una "Choose two" se esiste, poi quelle con più servizi del glossario tra le opzioni (distrattori confondibili). Generata con uno script dalla banca e dal glossario del 2026-12-11.

Totale: 122 domande.

| Argomento | Domanda | Choose two | Schede del glossario nelle opzioni |
|---|---|---|---|
| wa | q-0626 | sì | control-tower |
| wa | q-0248 |  | config, trusted-advisor, well-architected-tool |
| wa | q-0011 |  |  |
| wa | q-0036 |  |  |
| wa | q-0066 |  |  |
| infra | q-0264 | sì | cloudfront, ebs, efs, rds, route53 |
| infra | q-0263 |  | cloudfront, lambda, local-zones, outposts |
| infra | q-0129 |  | cloudfront, local-zones, outposts |
| infra | q-0128 |  | cloudfront, local-zones |
| infra | q-0126 |  | ec2 |
| iam | q-0591 | sì | ec2, iam, secrets-manager |
| iam | q-0585 |  | directory-service, ec2, iam, iam-identity-center, vpc |
| iam | q-0094 |  | cloudtrail, iam, macie, trusted-advisor |
| iam | q-0319 |  | cognito, directory-service, iam, iam-identity-center |
| iam | q-0500 |  | cognito, directory-service, iam, iam-identity-center |
| iam | q-0546 |  | cognito, directory-service, iam, iam-identity-center |
| iam | q-0571 |  | cognito, directory-service, iam, iam-identity-center |
| vpc | q-0620 | sì | dynamodb, s3, vpc |
| vpc | q-0409 |  | config, ec2, s3, vpc |
| vpc | q-0496 |  | athena, config, guardduty, vpc |
| vpc | q-0271 |  | iam, transit-gateway, vpc |
| vpc | q-0499 |  | athena, config, vpc |
| sgnacl | q-0590 | sì | vpc, waf |
| sgnacl | q-0402 |  | cloudfront, shield, vpc |
| sgnacl | q-0002 |  | shield, vpc |
| sgnacl | q-0102 |  | vpc, waf |
| sgnacl | q-0003 |  | vpc |
| conn | q-0004 |  | api-gateway, elb, transit-gateway, vpc |
| conn | q-0104 |  | direct-connect, global-accelerator, site-to-site-vpn, vpc |
| conn | q-0256 |  | aws-backup, cloudfront, site-to-site-vpn, vpc |
| conn | q-0257 |  | direct-connect, global-accelerator, site-to-site-vpn, vpc |
| conn | q-0001 |  | s3, site-to-site-vpn, vpc |
| ec2 | q-0611 | sì | athena, ec2, elb |
| ec2 | q-0219 |  | ecs, lambda, step-functions |
| ec2 | q-0623 | sì | compute-optimizer, ebs, ec2 |
| ec2 | q-0168 |  | cloudtrail, ec2 |
| ec2 | q-0214 |  | dynamodb, ec2 |
| ebs | q-0617 | sì | ebs, ec2 |
| ebs | q-0054 |  | ebs, ec2, efs, s3 |
| ebs | q-0251 |  | ebs, efs, lambda |
| ebs | q-0053 |  | ebs, ec2 |
| ebs | q-0174 |  | ebs, s3 |
| s3 | q-0597 | sì | s3, vpc |
| s3 | q-0337 |  | cloudfront, efs, route53, s3 |
| s3 | q-0055 |  | s3, site-to-site-vpn, vpc |
| s3 | q-0176 |  | cloudtrail, ec2, lambda |
| s3 | q-0468 |  | iam, s3, vpc |
| s3 | q-0515 |  | ebs, efs, s3 |
| s3 | q-0554 |  | ebs, ec2, s3 |
| files | q-0614 | sì | ebs, efs, fsx-lustre, fsx-windows, storage-gateway |
| files | q-0160 |  | ebs, efs, fsx-lustre, fsx-windows, rds |
| files | q-0179 |  | datasync, direct-connect, efs, storage-gateway, transfer-family |
| files | q-0182 |  | datasync, ec2, s3, storage-gateway, transfer-family |
| files | q-0540 |  | datasync, ec2, efs, s3, storage-gateway |
| db | q-0600 | sì | aurora, aws-backup, dynamodb, ebs, rds |
| db | q-0119 |  | directory-service, iam, rds, secrets-manager, vpc |
| db | q-0470 |  | iam, kms, rds, secrets-manager, systems-manager |
| db | q-0061 |  | dynamodb, lambda, rds, sqs |
| db | q-0080 |  | aurora, ec2, rds, redshift |
| db | q-0186 | sì | application-migration-service, datasync, dms, s3 |
| db | q-0308 |  | iam, kms, rds, vpc |
| ddb | q-0618 | sì | dynamodb, elasticache, rds |
| ddb | q-0184 |  | cloudfront, dynamodb, elasticache |
| ddb | q-0381 |  | dynamodb, lambda, s3 |
| ddb | q-0389 |  | dynamodb, elasticache, rds |
| ddb | q-0427 |  | dynamodb, ec2, elasticache |
| mon | q-0594 | sì | cloudtrail, config, iam |
| mon | q-0569 |  | cloudwatch, config, inspector, kms, s3, trusted-advisor, vpc |
| mon | q-0122 |  | cloudtrail, cloudwatch, config, ebs, ec2, inspector |
| mon | q-0372 |  | cloudtrail, config, inspector, security-hub, systems-manager, trusted-advisor |
| mon | q-0196 |  | cloudtrail, ec2, eventbridge, lambda, sqs |
| elb | q-0033 | sì | dynamodb, ebs, elasticache, elb |
| elb | q-0404 |  | iam, iam-identity-center, waf |
| elb | q-0452 |  | elb, global-accelerator, route53 |
| elb | q-0596 | sì | acm, ec2, elb |
| elb | q-0599 | sì | ec2, ec2-auto-scaling, elb |
| iac | q-0607 | sì | cloudformation |
| iac | q-0023 |  | ec2, site-to-site-vpn, systems-manager, vpc |
| iac | q-0155 |  | aws-backup, cloudformation, ec2, vpc |
| iac | q-0274 |  | config, ec2, inspector, systems-manager |
| iac | q-0275 |  | aws-backup, ec2, systems-manager |
| cont | q-0605 | sì | ec2, ecr, ecs, elb, fargate |
| cont | q-0125 |  | ecr, guardduty, inspector, macie |
| cont | q-0204 |  | ec2, ecs, eks, fargate |
| cont | q-0280 |  | ec2, ecs, eks, fargate |
| cont | q-0048 |  | ec2, ecs, fargate |
| msg | q-0608 | sì | data-firehose, eventbridge, sqs, step-functions |
| msg | q-0568 |  | ec2, lambda, rds, sns, sqs |
| msg | q-0028 |  | eventbridge, lambda, sns, sqs |
| msg | q-0035 |  | ec2, s3, sns, sqs |
| msg | q-0037 |  | ec2, lambda, sqs, step-functions |
| msg | q-0047 |  | amazon-mq, kinesis-data-streams, sns, sqs |
| msg | q-0145 |  | api-gateway, dynamodb, lambda, sqs |
| edge | q-0610 | sì | cloudfront, global-accelerator, route53, s3 |
| edge | q-0564 |  | api-gateway, aurora, cloudfront, dynamodb, ec2, ec2-auto-scaling, eks, elb, lambda, rds |
| edge | q-0050 |  | cloudfront, elb, global-accelerator, route53 |
| edge | q-0245 |  | cloudfront, ec2, fargate, route53 |
| edge | q-0531 |  | cloudfront, global-accelerator, route53, s3 |
| edge | q-0533 |  | cloudfront, elb, global-accelerator, route53 |
| edge | q-0572 |  | cloudfront, elb, global-accelerator, route53 |
| sec | q-0593 | sì | guardduty, inspector, macie, s3, trusted-advisor |
| sec | q-0012 |  | config, eventbridge, guardduty, lambda, macie, s3, sns, vpc |
| sec | q-0407 |  | control-tower, guardduty, inspector, macie, security-hub |
| sec | q-0007 |  | guardduty, inspector, shield, waf |
| sec | q-0108 |  | guardduty, inspector, macie, shield |
| sec | q-0109 |  | config, iam, iam-identity-center, network-firewall |
| sec | q-0321 |  | cloudtrail, cloudwatch, guardduty, vpc |
| dr | q-0153 | sì | ebs, ec2, s3 |
| dr | q-0042 |  | aws-backup, ebs, lambda, organizations |
| dr | q-0152 |  | aws-backup, datasync, dms, elastic-disaster-recovery |
| dr | q-0154 |  | elb, route53, vpc |
| dr | q-0379 |  | aws-backup, elastic-disaster-recovery, trusted-advisor |
| cost | q-0621 | sì | budgets, cloudtrail, cost-explorer, trusted-advisor |
| cost | q-0552 |  | athena, budgets, cost-explorer, ec2, s3, trusted-advisor |
| cost | q-0567 |  | budgets, cost-explorer, rds, redshift, trusted-advisor |
| cost | q-0076 |  | budgets, cloudwatch, cost-explorer, trusted-advisor |
| cost | q-0077 |  | cloudwatch, config, cost-explorer, vpc |
| data | q-0613 | sì | data-firehose, kinesis-data-streams, rds, sqs |
| data | q-0058 |  | data-firehose, datasync, ec2, kinesis-data-streams, lambda, sqs |
| data | q-0065 |  | amazon-mq, dynamodb, ec2, emr, glue, lambda |
| data | q-0057 |  | athena, ec2, emr, rds, redshift |
| data | q-0062 |  | dynamodb, elasticache, rds, redshift |

## Glossario (T044)

78 schede: acm, amazon-mq, api-gateway, application-migration-service, athena, aurora, aws-backup, budgets, cloudformation, cloudfront, cloudhsm, cloudtrail, cloudwatch, cognito, compute-optimizer, config, control-tower, cost-explorer, data-firehose, datasync, direct-connect, directory-service, dms, documentdb, dynamodb, ebs, ec2, ec2-auto-scaling, ecr, ecs, efs, eks, elastic-disaster-recovery, elasticache, elb, emr, eventbridge, fargate, fsx-lustre, fsx-windows, global-accelerator, glue, guardduty, iam, iam-identity-center, inspector, kinesis-data-streams, kms, lake-formation, lambda, local-zones, macie, msk, neptune, network-firewall, opensearch, organizations, outposts, quicksight, rds, redshift, route53, s3, secrets-manager, security-hub, shield, site-to-site-vpn, sns, sqs, step-functions, storage-gateway, systems-manager, transfer-family, transit-gateway, trusted-advisor, vpc, waf, well-architected-tool.

Scelte dai servizi più citati nelle risposte corrette (riga `glossary: most cited without a card` di `validate.py`) e dai confronti; copertura misurata da `validate.py`.
