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
