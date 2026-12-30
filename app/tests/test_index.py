def test_index(app, client): #app y client hacen referencia a confitest
    response=client.get('/') #Miramos la respuesta de esta ruta
    assert response.status_code == 302
    assert response.headers['Location'] == '/tasks/'