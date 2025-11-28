var updateBtns = document.getElementsByClassName('update-cart');

for (var i = 0; i < updateBtns.length; i++) {
    updateBtns[i].addEventListener('click', function(){
        var productId = this.dataset.product;
        var action = this.dataset.action;
        console.log('CLICK: productId:', productId, 'Action:', action);
        console.log('user:', user);

        if (user === 'AnonymousUser' || !user || user === 'None') {
            alert('Vui lòng đăng nhập!');
        } else {
            console.log('GỌI updateUserOrder...');
            updateUserOrder(productId, action);
        }
    });
}

function updateUserOrder(productId, action){
    console.log('GỬI POST /update_item/...');
    fetch('/update_item/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrftoken,
        },
        body: JSON.stringify({
            'productId': productId,
            'action': action
        })
    })
    .then(response => {
        console.log('Status:', response.status);
        if (!response.ok) throw new Error('HTTP ' + response.status);
        return response.json();
    })
    .then(data => {
        console.log('THÀNH CÔNG:', data);
        location.reload();
    })
    .catch(err => {
        console.error('LỖI:', err);
        alert('Lỗi: ' + err.message);
    });
}