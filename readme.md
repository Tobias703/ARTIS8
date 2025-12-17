# Mass Mailer
## Usage:
### .env
Create a `.env` file in the root directory of this Project
Example content: 
```
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
# 465 for SSL
SMTP_USER=mymail@gmail.com
SMTP_PASS=aaaabbbbccccdddd
FROM_ADDR=idonotexist@fake.com
```
For the Password, if you are using a google account, access your settings, look for "App password" generate a new app password, which should be 16 letters long and paste that (without spaces!) into the `.env`

### mails.txt
Create a `mails.txt` file, that contains your target email addresses, seperated by newlines.

### Starting the Script
Run the script by selecting your `mails.txt` file and the Template. Templates are found in-code.\
Example: `python main.py announcement emails.txt`