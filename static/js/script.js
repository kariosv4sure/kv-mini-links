const shortenBtn = document.getElementById('shortenBtn');
const longUrlInput = document.getElementById('longUrl');
const customCodeInput = document.getElementById('customCode');
const resultDiv = document.getElementById('result');
const shortLink = document.getElementById('shortLink');
const copyBtn = document.getElementById('copyBtn');

shortenBtn.addEventListener('click', async () => {
    const long_url = longUrlInput.value.trim();
    const custom_code = customCodeInput.value.trim();
    if (!long_url) return alert('Please enter a URL!');

    try {
        const response = await fetch('/shorten', {
            method:'POST',
            headers:{'Content-Type':'application/json'},
            body: JSON.stringify({long_url, custom_code})
        });
        const data = await response.json();
        if(data.short_url){
            shortLink.href = data.short_url;
            shortLink.textContent = data.short_url;
            resultDiv.classList.remove('hidden');
        } else {
            alert(data.error || 'Something went wrong!');
        }
    } catch(err){
        alert('Error connecting to server!');
    }
});

copyBtn.addEventListener('click', () => {
    navigator.clipboard.writeText(shortLink.textContent);
    alert('Copied to clipboard!');
});
