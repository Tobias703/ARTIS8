# Mass Mailer
## Requirements:
### If you are planning to use this script in Template-mode only, you will need the following:
- An installed version of Python
### If you also want to use the script in AI-mode, you will also need:
- docker compose
#### And optionally, if you have an NVIDIA GPU:
- nvidia container toolkit
- cuda 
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

## Starting the Script
### Template Mode
Run the script by selecting the Template. Templates are found in-code. It will automatically use a file named `mails.txt` for the mails, as described above.\
Example: `python main.py announcement`

### AI Mode
The Script can also query an AI to automatically generate a phishing-mail for you to make detection of templates more difficult. To do this, you first have to start the ollama-docker container by using `docker compose up -d` in the terminal.\
You first have to install the LLM you want to use in the container. since `mistral-nemo` is the default in this project, you can install it using: `docker exec -it ollama ollama pull mistral-nemo`. To change the model, you have to install the new model in ollama and change it's name in the `MODEL` variable inside `client.py`.\
Now, you can start the script as you normally would via Pyhton without any parameters: `python main.py`.\
The first run of the script might take a very long while, as ollama first has to download the over 7 GB heavy `mistral-nemo`, which is the AI used, to generate the mails.