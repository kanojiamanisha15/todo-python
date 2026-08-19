from fastapi import status

def delete_files(test_client, file_id, auth_headers, expected_status=status.HTTP_204_NO_CONTENT):
    response = test_client.delete(f"/tasks/files/{file_id}", headers=auth_headers)
    assert response.status_code == expected_status
    return response