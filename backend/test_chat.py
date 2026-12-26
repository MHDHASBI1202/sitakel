import unittest
from unittest.mock import patch
from backend.chat import respond

rows=[
    dict(id=1,kind='Perda',title='Denda Administratif',number='10',year=2024,pdf=1),
    dict(id=2,kind='Pergub',title='Tata Kerja',number='10',year=2024,pdf=2),
    dict(id=3,kind='UPTD',title='Balai Teknik',parent='Dinas Pekerjaan Umum'),
    dict(id=4,kind='UPTD',title='Balai Teknik Rahasia',public=0),
]

class PublicSearch(unittest.TestCase):
    @patch('backend.chat.parse',return_value=('cari_profil',[]))
    def test_conversational_variants(self,_):
        from backend.relevance import query_tokens
        catalogue = rows + [dict(id=5,kind='Perda',title='Pasar Rakyat',number='17',year=2023,pdf=5)]
        for q,expected in [('Pak, ada Perda pasar rakyat gak ya?',5),
                           ('Punya Perda pasar rakyat gk kak?',5),
                           ('Boleh tau alamat Balai Teknik, Bang?',3),
                           ('Yang membawahi Balai Teknik tuh dinas mana?',3)]:
            with self.subTest(q=q):
                self.assertEqual([i['id'] for i in respond(q,catalogue)['items']],[expected])
        for q in ['Itu termasuk dinas mana?', 'Ini masuk OPD mana?']:
            self.assertEqual(respond(q,catalogue)['mode'],'klarifikasi')
        for q in ['Cara jadi staf di dinas pendidikan?', 'Mau mendaftar kerja di Balai Teknik']:
            self.assertEqual(respond(q,catalogue)['mode'],'luar_domain')
        self.assertIn('ibu',query_tokens('Perda tentang kesehatan ibu dan anak'))
        self.assertIn('tidak',query_tokens('Adakah Pergub tentang usaha tidak berizin?'))

    @patch('backend.chat.parse',return_value=(None,[]))
    def test_fallback(self,_):
        for q,ids in [('Minta salinan Perda tentang denda administratif',[1]),
                      ('Kirim perguub no 10/2024',[2]),
                      ('Kirim Pergub no 11/2024',[]),
                      ('List UPTD Dinas Pekerjaan Umum',[3])]:
            with self.subTest(q=q):
                self.assertEqual([i['id'] for i in respond(q,rows)['items']],ids)

    @patch('backend.chat.parse',return_value=('cari_perda',[]))
    def test_boundary(self,_):
        for q in ['Berapa denda di Perda 10?', 'Ringkasan Pergub Tata Kerja', 'Nomor ponsel staf Balai Teknik']:
            self.assertEqual(respond(q,rows)['mode'],'luar_domain')
        self.assertEqual(respond('Tolong cari Perda yang tadi',rows)['mode'],'klarifikasi')
        self.assertEqual(respond('Perda 10 dan 11',rows)['mode'],'klarifikasi')

    @patch('backend.chat.parse',return_value=('cari_profil',[]))
    def test_employment_or_directory(self,_):
        offices=[dict(id=11,kind='UPTD',title='Balai Industri',parent='Dinas Tenaga Kerja')]
        self.assertEqual(respond('Daftar UPTD di bawah Disnaker',offices)['items'],offices)
        for q in ['Bisa daftar kerja di Disnaker?', 'Cara jadi pegawai Balai Industri?']:
            self.assertEqual(respond(q,offices)['mode'],'luar_domain')

    @patch('backend.chat.parse',return_value=('cari_perda',[]))
    def test_source_title(self,_):
        laws=[dict(id=10,kind='Perda',number='51',year=2022,title='Sumber Daya Air',pdf=77)]
        self.assertEqual(respond('Sumber aturan tentang sumber daya air ada ngga?',laws)['items'],laws)
        self.assertEqual(respond('Perda 52 tahun 2022 udah ada?',laws)['items'],[])

    @patch('backend.chat.parse',return_value=('cari_profil',[]))
    def test_office_and_service_boundaries(self,_):
        source=[dict(id=2,kind='Perangkat daerah',title='Dinas Tenaga Kerja',address='Solok')]
        self.assertEqual(respond('Di kota mana kantor disnaker pak bisa bantu?',source)['items'],source)
        for q in ['Alamat rumah pegawai dinas tenaga kerja?', 'Hari Minggu kantor Disnaker buka?',
                  'Hotel di sekitar kantor Disnaker?', 'Perda gugur karena Pergub?']:
            self.assertEqual(respond(q,source)['mode'],'luar_domain',q)

    @patch('backend.chat.parse',return_value=('cari_pergub',[]))
    def test_document_vs_opening_hours(self,_):
        laws=[dict(id=3,kind='Pergub',number='17',year=2023,title='Jam Kerja Pegawai',pdf=55)]
        self.assertEqual(respond('Tolong kirim pergub jam kerja pegawai',laws)['items'],laws)
        self.assertEqual(respond('Menurut pergub jam kerja sampai pukul berapa?',laws)['mode'],'luar_domain')
