# terraform-github

Управление учебным репозиторием GitHub средствами Terraform
(практическая работа № 13, Infrastructure as Code).

## Назначение

HCL-конфигурация создаёт публичный репозиторий `devops-terraform-lab`
и управляет его настройками: защита ветки `main`, коллаборатор
и webhook. Провайдер `integrations/github` версии 6.8.0.

## Подготовка

1. Скопируйте пример переменных и замените заглушки:

   ```bash
   cp terraform.tfvars.example terraform.tfvars
   ```

   `github_owner` — ваш логин GitHub, `collaborator_login` — логин
   согласившегося участвовать одногруппника, `webhook_url` — HTTPS URL
   учебного канала событий (в Git не включается).

2. Задайте токен в текущем терминале (classic, область `public_repo`,
   минимальный срок действия):

   ```bash
   umask 077
   read -r -s -p 'GitHub token: ' GITHUB_TOKEN
   printf '\n'
   export GITHUB_TOKEN
   ```

3. Инициализируйте проект и проверьте план:

   ```bash
   terraform init
   terraform plan
   ```

4. Применяйте только просмотренный план:

   ```bash
   terraform plan -out=lab.tfplan
   terraform apply lab.tfplan
   ```

## Примечания

- Для новой инфраструктуры имя должно быть свободно; для существующей
  нужен исходный state либо импорт объектов. Клонирование Git-репозитория
  состояние Terraform не восстанавливает.
- `terraform.tfvars` и `*.tfstate` в Git не хранятся (см. `.gitignore`).
- Использован провайдер 6.8.0 вместо указанного в методичке 6.7.2:
  версия 6.7.2 не проходит внутреннюю валидацию провайдера
  (`InternalValidate`, ресурс `github_actions_secret`) на Terraform
  1.6.6–1.13.5, конфигурация с ней не планируется и не применяется.
