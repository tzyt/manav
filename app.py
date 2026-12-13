from flask  import Flask

app = Flask(__name__)
@app.route('/')
def anasayfa():
	return "Merhaba İlk Flask Denemesi <a href=' /hakkimizda '>Hakkımda Sayfası  </a>---- <a href='/iletisim'> İletişim Sayfası </a> "

@app.route('/hakkimizda')
def hakkimizda():
	return "Hakkımızda Sayfası Hakkımızda  olanlar hakkında bilgi verir <a href=' / '>Anasayfa</a>   "
	
@app.route('/iletisim')
def iletisim():
	return """
bu bir iletişim sayfasıdır. <a href=' /'>Anasayfa</a>
<form><label> Adınız Soyadınız: </label>
<input type= "text" name= "ad">
<button type="submit">gönder</button>
</form>
"""
if __name__ == '__main__':
	app.run(debug=True)

