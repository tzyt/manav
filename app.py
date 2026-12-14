import os
import re
import secrets
from flask import Flask, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "gelistirme-gizli-anahtari")

KONU_SECENEKLERI = [
	("genel", "Genel Bilgi"),
	("destek", "Teknik Destek"),
	("oneri", "Öneri / Geri Bildirim"),
	("isbirligi", "İş Birliği"),
	("diger", "Diğer"),
]
KONU_HARITASI = dict(KONU_SECENEKLERI)
EPOSTA_DESENI = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
TELEFON_DESENI = re.compile(r"^[0-9+\-\s()]{7,20}$")


def csrf_token_al():
	if "csrf_token" not in session:
		session["csrf_token"] = secrets.token_hex(32)
	return session["csrf_token"]


@app.route('/')
def anasayfa():
	return "Merhaba İlk Flask Denemesi <a href='/hakkimizda'>Hakkımda Sayfası</a> ---- <a href='/iletisim'>İletişim Sayfası</a>"


@app.route('/hakkimizda')
def hakkimizda():
	return "Hakkımızda Sayfası Hakkımızda olanlar hakkında bilgi verir <a href='/'>Anasayfa</a>"


@app.route('/iletisim', methods=['GET', 'POST'])
def iletisim():
	hatalar = {}
	form_verisi = {}

	if request.method == 'POST':
		gelen_token = request.form.get('csrf_token', '')
		beklenen_token = session.get('csrf_token', '')

		form_verisi = {
			'ad': request.form.get('ad', '').strip(),
			'eposta': request.form.get('eposta', '').strip(),
			'telefon': request.form.get('telefon', '').strip(),
			'konu': request.form.get('konu', '').strip(),
			'mesaj': request.form.get('mesaj', '').strip(),
		}

		if not beklenen_token or not secrets.compare_digest(gelen_token, beklenen_token):
			hatalar['genel'] = "Güvenlik doğrulaması başarısız oldu. Lütfen formu tekrar gönderin."

		if len(form_verisi['ad']) < 2:
			hatalar['ad'] = "Lütfen adınızı ve soyadınızı girin (en az 2 karakter)."
		elif len(form_verisi['ad']) > 100:
			hatalar['ad'] = "Ad soyad en fazla 100 karakter olabilir."

		if not form_verisi['eposta']:
			hatalar['eposta'] = "Lütfen e-posta adresinizi girin."
		elif not EPOSTA_DESENI.match(form_verisi['eposta']) or len(form_verisi['eposta']) > 120:
			hatalar['eposta'] = "Lütfen geçerli bir e-posta adresi girin."

		if form_verisi['telefon'] and not TELEFON_DESENI.match(form_verisi['telefon']):
			hatalar['telefon'] = "Lütfen geçerli bir telefon numarası girin."

		if form_verisi['konu'] not in KONU_HARITASI:
			hatalar['konu'] = "Lütfen listeden bir konu seçin."

		if len(form_verisi['mesaj']) < 10:
			hatalar['mesaj'] = "Mesajınız en az 10 karakter olmalıdır."
		elif len(form_verisi['mesaj']) > 1000:
			hatalar['mesaj'] = "Mesajınız en fazla 1000 karakter olabilir."

		if not hatalar:
			session['gonderilen_mesaj'] = {
				'ad': form_verisi['ad'],
				'eposta': form_verisi['eposta'],
				'telefon': form_verisi['telefon'],
				'konu': KONU_HARITASI[form_verisi['konu']],
				'mesaj': form_verisi['mesaj'],
			}
			return redirect(url_for('iletisim'))

		return (
			render_template(
				'iletisim.html',
				konu_secenekleri=KONU_SECENEKLERI,
				form_verisi=form_verisi,
				hatalar=hatalar,
				gonderilen_mesaj=None,
				csrf_token=csrf_token_al(),
			),
			400,
		)

	gonderilen_mesaj = session.pop('gonderilen_mesaj', None)
	return render_template(
		'iletisim.html',
		konu_secenekleri=KONU_SECENEKLERI,
		form_verisi=form_verisi,
		hatalar=hatalar,
		gonderilen_mesaj=gonderilen_mesaj,
		csrf_token=csrf_token_al(),
	)


if __name__ == '__main__':
	app.run(debug=True)
