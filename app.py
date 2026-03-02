from flask import Flask, render_template, request
import string

app = Flask(__name__)
ALPHABET = string.ascii_uppercase


def mod_inverse(a, m):
    for i in range(1, m):
        if (a * i) % m == 1:
            return i
    return None


def clean_text(text):
    return ''.join([c for c in text.upper() if c in ALPHABET])


# ================= VIGENERE =================

def vigenere_encrypt(text, key):
    text, key = text.upper(), key.upper()
    result, j = "", 0

    for char in text:
        if char in ALPHABET:
            result += ALPHABET[(ALPHABET.index(char) +
                                ALPHABET.index(key[j % len(key)])) % 26]
            j += 1
        else:
            result += char
    return result


def vigenere_decrypt(text, key):
    text, key = text.upper(), key.upper()
    result, j = "", 0

    for char in text:
        if char in ALPHABET:
            result += ALPHABET[(ALPHABET.index(char) -
                                ALPHABET.index(key[j % len(key)])) % 26]
            j += 1
        else:
            result += char
    return result


# ================= AFFINE =================

def affine_encrypt(text, a, b):
    return ''.join(
        ALPHABET[(a * ALPHABET.index(c) + b) % 26] if c in ALPHABET else c
        for c in text.upper()
    )


def affine_decrypt(text, a, b):
    a_inv = mod_inverse(a, 26)
    if a_inv is None:
        return "a tidak memiliki inverse mod 26"

    return ''.join(
        ALPHABET[(a_inv * (ALPHABET.index(c) - b)) % 26] if c in ALPHABET else c
        for c in text.upper()
    )


# ================= PLAYFAIR =================

def generate_playfair_matrix(key):
    key = key.upper().replace("J", "I")
    matrix = ""
    for char in key + ALPHABET:
        if char not in matrix and char != "J":
            matrix += char
    return [list(matrix[i:i+5]) for i in range(0, 25, 5)]


def find_position(matrix, char):
    for r in range(5):
        for c in range(5):
            if matrix[r][c] == char:
                return r, c


def playfair_encrypt(text, key):
    matrix = generate_playfair_matrix(key)
    text = clean_text(text).replace("J", "I")
    if len(text) % 2 != 0:
        text += "X"

    result = ""
    for i in range(0, len(text), 2):
        a, b = text[i], text[i+1]
        r1, c1 = find_position(matrix, a)
        r2, c2 = find_position(matrix, b)

        if r1 == r2:
            result += matrix[r1][(c1+1)%5] + matrix[r2][(c2+1)%5]
        elif c1 == c2:
            result += matrix[(r1+1)%5][c1] + matrix[(r2+1)%5][c2]
        else:
            result += matrix[r1][c2] + matrix[r2][c1]

    return result


def playfair_decrypt(text, key):
    matrix = generate_playfair_matrix(key)
    text = clean_text(text)
    result = ""

    for i in range(0, len(text), 2):
        a, b = text[i], text[i+1]
        r1, c1 = find_position(matrix, a)
        r2, c2 = find_position(matrix, b)

        if r1 == r2:
            result += matrix[r1][(c1-1)%5] + matrix[r2][(c2-1)%5]
        elif c1 == c2:
            result += matrix[(r1-1)%5][c1] + matrix[(r2-1)%5][c2]
        else:
            result += matrix[r1][c2] + matrix[r2][c1]

    return result


# ================= HILL =================

def hill_encrypt(text, key):
    text = clean_text(text)
    if len(text) % 2 != 0:
        text += "X"

    result = ""
    for i in range(0, len(text), 2):
        x1 = ALPHABET.index(text[i])
        x2 = ALPHABET.index(text[i+1])
        c1 = (key[0][0]*x1 + key[0][1]*x2) % 26
        c2 = (key[1][0]*x1 + key[1][1]*x2) % 26
        result += ALPHABET[c1] + ALPHABET[c2]
    return result


def hill_decrypt(text, key):
    det = (key[0][0]*key[1][1] - key[0][1]*key[1][0]) % 26
    det_inv = mod_inverse(det, 26)
    if det_inv is None:
        return "Matrix tidak invertible mod 26"

    inv = [
        [( key[1][1]*det_inv)%26, (-key[0][1]*det_inv)%26],
        [(-key[1][0]*det_inv)%26, ( key[0][0]*det_inv)%26]
    ]
    return hill_encrypt(text, inv)


# ================= ENIGMA =================

def enigma_process(text, key):
    shift = ALPHABET.index(key[0].upper())
    result = ""
    for char in text.upper():
        if char in ALPHABET:
            new_index = (ALPHABET.index(char) + shift) % 26
            result += ALPHABET[new_index]
            shift = (shift + 1) % 26
        else:
            result += char
    return result


# ================= ROUTE =================

@app.route("/", methods=["GET", "POST"])
def index():
    output = ""
    error = ""
    matrix_html = ""

    if request.method == "POST":
        cipher = request.form.get("cipher")
        text = request.form.get("text")
        key = request.form.get("key")
        mode = request.form.get("mode")

        try:
            if cipher == "vigenere":
                output = vigenere_encrypt(text,key) if mode=="encrypt" else vigenere_decrypt(text,key)

            elif cipher == "affine":
                a,b = map(int,key.split(","))
                output = affine_encrypt(text,a,b) if mode=="encrypt" else affine_decrypt(text,a,b)

            elif cipher == "playfair":
                matrix = generate_playfair_matrix(key)
                matrix_html = "<table class='table table-bordered text-center text-light'>"
                for row in matrix:
                    matrix_html += "<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>"
                matrix_html += "</table>"
                output = playfair_encrypt(text,key) if mode=="encrypt" else playfair_decrypt(text,key)

            elif cipher == "hill":
                nums = list(map(int,key.split(",")))
                matrix = [[nums[0],nums[1]],[nums[2],nums[3]]]
                matrix_html = "<table class='table table-bordered text-center text-light'>"
                for row in matrix:
                    matrix_html += "<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>"
                matrix_html += "</table>"
                output = hill_encrypt(text,matrix) if mode=="encrypt" else hill_decrypt(text,matrix)

            elif cipher == "enigma":
                output = enigma_process(text,key)

        except:
            error = "Format key salah."

    return render_template("index.html", output=output, error=error, matrix=matrix_html)


if __name__ == "__main__":
    app.run(debug=True)