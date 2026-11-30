# Klein's own lab programs (from his reports lab-1..10, all ran in SimulIDE). Transcribed from the screenshots/text of the reports.
L1='''int main(void)
{
    return 0;
}
'''
L2_BLINK='''#include <avr/io.h>
#include <util/delay.h>

int main(void)
{
    DDRB |= (1 << PB0);

    while (1)
    {
        PORTB |= (1 << PB0);
        _delay_ms(500);

        PORTB &= ~(1 << PB0);
        _delay_ms(500);
    }

    return 0;
}
'''
L2_TWO='''#include <avr/io.h>
#include <util/delay.h>

int main(void)
{
    DDRB |= (1 << PB0);
    DDRC |= (1 << PC0);

    while (1)
    {
        PORTB |= (1 << PB0);
        PORTC &= ~(1 << PC0);
        _delay_ms(500);

        PORTB &= ~(1 << PB0);
        PORTC |= (1 << PC0);
        _delay_ms(500);
    }

    return 0;
}
'''
L2_EIGHT='''#include <avr/io.h>
#include <util/delay.h>

int main(void)
{
    unsigned char i;

    DDRD = 0xFF;
    PORTD = 0x00;

    while (1)
    {
        for (i = 0; i < 8; i++)
        {
            PORTD |= (1 << i);
            _delay_ms(200);
        }

        for (i = 0; i < 8; i++)
        {
            PORTD &= ~(1 << i);
            _delay_ms(200);
        }
    }

    return 0;
}
'''
L3_BLINK='''#include <avr/io.h>
#include <util/delay.h>

int main(void)
{
    DDRB |= (1 << PB0);
    DDRB &= ~(1 << PB1);

    while (1)
    {
        if ((PINB & (1 << PB1)) == 0)
        {
            PORTB |= (1 << PB0);
            _delay_ms(500);

            PORTB &= ~(1 << PB0);
            _delay_ms(500);
        }
        else
        {
            PORTB &= ~(1 << PB0);
        }
    }
}
'''
L3_TOGGLE='''#include <avr/io.h>
#include <util/delay.h>

int main(void)
{
    DDRB |= (1 << PB0);
    DDRB &= ~(1 << PB1);

    PORTB &= ~(1 << PB0);

    while (1)
    {
        if ((PINB & (1 << PB1)) == 0)
        {
            PORTB ^= (1 << PB0);
            _delay_ms(50);

            while ((PINB & (1 << PB1)) == 0)
            {
            }

            _delay_ms(50);
        }
    }
}
'''
L4_CC0='''#include <avr/io.h>

int main(void)
{
    DDRD = 0b01111111;
    PORTD = 0b00111111;

    while (1)
    {
    }

    return 0;
}
'''
L4_CA0='''#include <avr/io.h>

int main(void)
{
    DDRD = 0b01111111;
    PORTD = 0b01000000;

    while (1)
    {
    }

    return 0;
}
'''
L4_BDAY='''#include <avr/io.h>
#include <util/delay.h>

int main(void)
{
    DDRD = 0b01111111;

    while (1)
    {
        PORTD = 0b01011011;
        _delay_ms(1000);

        PORTD = 0b00111111;
        _delay_ms(1000);

        PORTD = 0b00111111;
        _delay_ms(1000);

        PORTD = 0b01101101;
        _delay_ms(1000);
    }

    return 0;
}
'''
L4_BTN='''#include <avr/io.h>
#include <util/delay.h>

int main(void)
{
    DDRD = 0b01111111;

    DDRB &= ~(1 << PB1);
    PORTB |= (1 << PB1);

    PORTD = 0b00111111;
    unsigned char digit = 0;

    while (1)
    {
        if ((PINB & (1 << PB1)) == 0)
        {
            if (digit == 0)
            {
                PORTD = 0b00000110;  // 1
                digit = 1;
            }
            else
            {
                PORTD = 0b00111111;  // 0
                digit = 0;
            }

            while ((PINB & (1 << PB1)) == 0)
            {
            }

            _delay_ms(50);
        }
    }

    return 0;
}
'''
SHOW4='''#include <avr/io.h>
#include <util/delay.h>

static void show4(unsigned char d1, unsigned char d2, unsigned char d3, unsigned char d4)
{
    PORTC = 0x0F;
    PORTD = d1;
    PORTC = 0x0E;
    _delay_ms(5);

    PORTC = 0x0F;
    PORTD = d2;
    PORTC = 0x0D;
    _delay_ms(5);

    PORTC = 0x0F;
    PORTD = d3;
    PORTC = 0x0B;
    _delay_ms(5);

    PORTC = 0x0F;
    PORTD = d4;
    PORTC = 0x07;
    _delay_ms(5);
}
'''
L5_FIX=SHOW4+'''
int main(void)
{
    DDRD = 0x7F;
    DDRC = 0x0F;

    while (1)
    {
        /* 20.05 -> 2005 */
        show4(0b01011011, 0b00111111, 0b00111111, 0b01101101);
    }
    return 0;
}
'''
L5_IF=SHOW4+'''
static unsigned char code_if(unsigned char n)
{
    if (n == 0) return 0b00111111;
    if (n == 1) return 0b00000110;
    if (n == 2) return 0b01011011;
    if (n == 3) return 0b01001111;
    if (n == 4) return 0b01100110;
    if (n == 5) return 0b01101101;
    if (n == 6) return 0b01111101;
    if (n == 7) return 0b00000111;
    if (n == 8) return 0b01111111;
    return 0b01101111;
}

int main(void)
{
    int n = 2005; /* туған жылды осы жерде өзгертуге болады */
    unsigned char n0, n1, n2, n3;

    n0 = n % 10;
    n1 = (n / 10) % 10;
    n2 = (n / 100) % 10;
    n3 = (n / 1000) % 10;

    DDRD = 0x7F;
    DDRC = 0x0F;

    while (1)
        show4(code_if(n3), code_if(n2), code_if(n1), code_if(n0));

    return 0;
}
'''
L5_SW=SHOW4+'''
static unsigned char code_switch(unsigned char n)
{
    switch (n)
    {
        case 0: return 0b00111111;
        case 1: return 0b00000110;
        case 2: return 0b01011011;
        case 3: return 0b01001111;
        case 4: return 0b01100110;
        case 5: return 0b01101101;
        case 6: return 0b01111101;
        case 7: return 0b00000111;
        case 8: return 0b01111111;
        default: return 0b01101111;
    }
}

int main(void)
{
    int n = 2005;
    unsigned char n0, n1, n2, n3;
    n0 = n % 10;
    n1 = (n / 10) % 10;
    n2 = (n / 100) % 10;
    n3 = (n / 1000) % 10;
    DDRD = 0x7F;
    DDRC = 0x0F;

    while (1)
        show4(code_switch(n3), code_switch(n2), code_switch(n1), code_switch(n0));
    return 0;
}
'''
L5_TAB=SHOW4+'''
static const unsigned char digits[10] = {0b00111111,0b00000110,0b01011011,0b01001111,0b01100110,0b01101101,0b01111101,0b00000111,0b01111111,0b01101111};

int main(void)
{
    int n = 2005;
    unsigned char n0, n1, n2, n3;
    n0 = n % 10;
    n1 = (n / 10) % 10;
    n2 = (n / 100) % 10;
    n3 = (n / 1000) % 10;
    DDRD = 0x7F;
    DDRC = 0x0F;

    while (1)
        show4(digits[n3], digits[n2], digits[n1], digits[n0]);
    return 0;
}
'''
L6='''#include <avr/io.h>
#include <util/delay.h>

static const unsigned char digits[10] = {0b00111111,0b00000110,0b01011011,0b01001111,0b01100110,0b01101101,0b01111101,0b00000111,0b01111111,0b01101111};

static void setup_ports(void)
{
    DDRD = 0x7F;       /* PD0-PD6: индикатор */
    DDRC = 0x07;       /* PC0-PC2: жолдар, PC3-PC5: бағандар */
    PORTC = 0x3F;      /* жолдар 1, бағандарға pull-up */
}

static unsigned char key(void)
{
    PORTC = 0x3E;      /* 1-жол = 0 */
    _delay_us(500);
    if ((PINC & (1 << PC3)) == 0) return 1;
    if ((PINC & (1 << PC4)) == 0) return 2;
    if ((PINC & (1 << PC5)) == 0) return 3;

    PORTC = 0x3D;      /* 2-жол = 0 */
    _delay_us(500);
    if ((PINC & (1 << PC3)) == 0) return 4;
    if ((PINC & (1 << PC4)) == 0) return 5;
    if ((PINC & (1 << PC5)) == 0) return 6;

    PORTC = 0x3B;      /* 3-жол = 0 */
    _delay_us(500);
    if ((PINC & (1 << PC3)) == 0) return 7;
    if ((PINC & (1 << PC4)) == 0) return 8;
    if ((PINC & (1 << PC5)) == 0) return 9;

    return 0;
}

int main(void)
{
    unsigned char pressed;
    setup_ports();
    while (1)
    {
        pressed = key();
        PORTD = digits[pressed];
    }
    return 0;
}
'''
L7_COMMON='''#define F_CPU 8000000UL

#include <avr/io.h>
#include <util/delay.h>
#include <stdint.h>
'''
L7_TAIL='''
static const uint8_t note_ocr[27] = {
    225,212,200,189,178,168,158,150,141,133,126,118,112,105,
    99,94,88,83,79,74,70,66,62,59,55,52,49
};

static void delay_ms_variable(uint16_t time_ms)
{
    while (time_ms--) _delay_ms(1);
}

static void sound_off(void)
{
    TCCR2 = 0;
    PORTB &= ~(1 << PB3);
}

static void play_note(uint8_t note, uint8_t duration)
{
    uint16_t time_ms = (uint16_t)duration * 100U;

    if (note == 0) {
        sound_off();
        delay_ms_variable(time_ms);
        return;
    }

    if (note >= 37 && note <= 63) {
        OCR2 = note_ocr[note - 37];
        TCCR2 = (1 << WGM21) | (1 << COM20) | (1 << CS22);
        delay_ms_variable(time_ms);
        sound_off();
        _delay_ms(30);
    }
}
'''
L7_1=L7_COMMON+'''
static const uint8_t durations[25] = {
    3,1,4,4,4,8,3,1,4,4,4,8,3,1,4,4,4,4,4,3,1,4,4,4,8
};

static const uint8_t notes[25] = {
    37,37,39,37,42,41,37,37,39,37,44,42,37,37,49,46,42,41,39,47,47,46,42,44,42
};
'''+L7_TAIL+'''
int main(void)
{
    uint8_t i;
    DDRB |= (1 << PB3); /* PB3 = OC2 audio output. */

    while (1) {
        for (i = 0; i < 25; i++) play_note(notes[i], durations[i]);
        sound_off();
        delay_ms_variable(1000);
    }
}
'''
L7_2=L7_COMMON+'''
static const uint8_t notes[64] = {
     0, 0,48,53,56,55,53,60,58,54,53,56,54,52,54,48,
    48,53,56,55,53,60,63,62,61,57,61,60,59,47,56,53,
     0,56,60,56,60,56,61,60,59,55,56,60,59,47,60,56,
    60,60,56,60,56,63,62,61,57,62,60,59,47,56,53, 0
};

static const uint8_t durations[64] = {
     4, 4, 4, 6, 2, 4, 8, 4,12,12, 6, 2, 4, 8, 4,20,
     4, 6, 2, 4, 8, 4, 8, 4, 8, 4, 6, 2, 4, 8, 4,12,
     8, 4, 8, 4, 8, 4, 8, 4, 8, 6, 2, 4, 8, 4,20, 4,
     4, 4, 4, 8, 4, 8, 4, 8, 4, 2, 2, 4, 8, 4,24, 4
};
'''+L7_TAIL+'''
int main(void)
{
    uint8_t i;
    DDRB |= (1 << PB3);

    while (1) {
        for (i = 0; i < 64; i++) play_note(notes[i], durations[i]);
        sound_off();
        delay_ms_variable(1000);
    }
}
'''
L8_1='''#define F_CPU 11059200UL
#include <avr/io.h>
#include <avr/interrupt.h>
#include <stdint.h>
volatile uint8_t n[6];
volatile uint8_t s = 0, m = 5, h = 20, i = 0;
volatile uint16_t periods = 0;
const uint8_t digits[10] = {0x3F,0x06,0x5B,0x4F,0x66,
                            0x6D,0x7D,0x07,0x7F,0x6F};
void convert_to_dec(void) {
    n[0]=h/10; n[1]=h%10; n[2]=m/10;
    n[3]=m%10; n[4]=s/10; n[5]=s%10;
}
void count_time(void) {
    if (++periods >= 675) {
        periods=0;
        if (++s >= 60) {
            s=0;
            if (++m >= 60) {
                m=0;
                if (++h >= 24) h=0;
            }
        }
    }
}
void dyn_ind(void) {
    uint8_t value;
    PORTC=0x3F;
    value=digits[n[i]];
    if ((i==1) || ((i==3) && (periods<337))) value|=0x80;
    PORTD=value;
    PORTC=0x3F & ~(1<<i);
    if (++i >= 6) i=0;
}
ISR(TIMER2_OVF_vect) {
    count_time(); convert_to_dec(); dyn_ind();
}
int main(void) {
    DDRD=0xFF; DDRC=0x3F; PORTC=0x3F;
    convert_to_dec();
    TCCR2=(1<<CS22);
    TIMSK=(1<<TOIE2);
    sei();
    while (1) { }
}
'''
L8_2=L8_1.replace('''void count_time(void) {
    if (++periods >= 675) {
        periods=0;
        if (++s >= 60) {
            s=0;
            if (++m >= 60) {
                m=0;
                if (++h >= 24) h=0;
            }
        }
    }
}''','''void count_time(void) {
    if (++periods >= 675) {
        periods=0;
        s++;
        if ((PINB & (1<<PB0)) == 0) {
            if (++h >= 24) h=0;
        }
        if ((PINB & (1<<PB1)) == 0) {
            if (++m >= 60) m=0;
        }
        if (s >= 60) {
            s=0;
            if (++m >= 60) {
                m=0;
                if (++h >= 24) h=0;
            }
        }
    }
}''').replace('''    DDRD=0xFF; DDRC=0x3F; PORTC=0x3F;
''','''    DDRD=0xFF; DDRC=0x3F; PORTC=0x3F;
    DDRB &= ~((1<<PB0) | (1<<PB1));
    PORTB |= (1<<PB0) | (1<<PB1);  // ішкі pull-up
''')
assert L8_2!=L8_1 and 'pull-up' in L8_2 and 'PINB' in L8_2
L9='''#define F_CPU 8000000UL
#include <avr/io.h>
#include <util/delay.h>
#define LCD_RS PC0
#define LCD_EN PC1
void lcd_pulse_enable(void) {
    PORTC |= (1 << LCD_EN);
    _delay_us(2);
    PORTC &= ~(1 << LCD_EN);
    _delay_us(50);
}
void lcd_command(unsigned char command) {
    PORTC &= ~(1 << LCD_RS);
    PORTD = command;
    lcd_pulse_enable();
}
void lcd_data(unsigned char data) {
    PORTC |= (1 << LCD_RS);
    PORTD = data;
    lcd_pulse_enable();
}
void lcd_string(const char *text) {
    while (*text != '\\0') lcd_data(*text++);
}
void lcd_init(void) {
    _delay_ms(20);
    lcd_command(0x38);
    lcd_command(0x01);
    _delay_ms(2);
    lcd_command(0x0C);
    lcd_command(0x06);
}
int main(void) {
    DDRD = 0xFF;
    DDRC |= (1 << LCD_RS) | (1 << LCD_EN);
    PORTC &= ~((1 << LCD_RS) | (1 << LCD_EN));
    lcd_init();
    lcd_command(0x80);
    lcd_string("Hello!");
    lcd_command(0xC0);
    lcd_string("Lab 9  ATmega8");
    while (1) { }
    return 0;
}
'''
L10='''#define F_CPU 8000000UL
#include <avr/io.h>
#include <util/delay.h>
#include <stdint.h>
const uint8_t digits[10] = {
    0x3F,0x06,0x5B,0x4F,0x66,
    0x6D,0x7D,0x07,0x7F,0x6F
};
uint16_t adc_read(void) {
    ADCSRA |= (1 << ADSC);
    while (ADCSRA & (1 << ADSC)) { }
    return ADC;
}
void display_digit(uint8_t pos, uint8_t digit, uint8_t dot) {
    PORTB = 0x0F;
    PORTD = digits[digit] | (dot ? 0x80 : 0x00);
    PORTB = 0x0F & ~(1 << pos);
    _delay_ms(5);
}
void display_voltage(uint16_t value) {
    uint8_t n0=value%10;
    uint8_t n1=(value/10)%10;
    uint8_t n2=(value/100)%10;
    uint8_t n3=(value/1000)%10;
    display_digit(0,n3,0);
    display_digit(1,n2,1);
    display_digit(2,n1,0);
    display_digit(3,n0,0);
}
int main(void) {
    DDRD=0xFF;
    DDRB=(DDRB&0xF0)|0x0F;
    PORTB|=0x0F;
    ADMUX=(1<<REFS1)|(1<<REFS0);       // 2.56 V, ADC0
    ADCSRA=(1<<ADEN)|(1<<ADPS2)|
            (1<<ADPS1)|(1<<ADPS0);    // divider 128
    while (1) {
        uint16_t measurement=adc_read();
        display_voltage(measurement);
    }
}
'''

L11_COMMON='''#define F_CPU 1000000UL
#include <avr/io.h>
#include <util/delay.h>
#include <stdint.h>
#define BAUD_RATE 1200UL
#define UBRR_VALUE ((F_CPU/(16UL*BAUD_RATE))-1UL)
static void usart_init(void) {
    UBRRH = (uint8_t)(UBRR_VALUE >> 8);
    UBRRL = (uint8_t)UBRR_VALUE;
    UCSRA = 0;
    UCSRB = (1<<RXEN) | (1<<TXEN);
    UCSRC = (1<<URSEL) | (1<<UCSZ1) | (1<<UCSZ0);
}
static void usart_transmit(uint8_t data) {
    while ((UCSRA & (1<<UDRE)) == 0) { }
    UDR = data;
}
'''
L11_1=L11_COMMON+'''int main(void) {
    const char text[] = "Erasyl\\r\\n";
    uint8_t i = 0;
    usart_init();
    _delay_ms(100);
    while (text[i] != '\\0') usart_transmit(text[i++]);
    while (1) { }
}
'''
L11_RX='''static uint8_t usart_receive(void) {
    while ((UCSRA & (1<<RXC)) == 0) { }
    return UDR;
}
static void usart_print(const char *s) {
    while (*s) usart_transmit((uint8_t)*s++);
}
'''
L11_MAIN='''int main(void) {
    uint8_t command;
    DDRB |= (1<<PB0);
    PORTB &= ~(1<<PB0);
    usart_init();
    usart_print("Type 1=ON, 0=OFF\\r\\n");
    while (1) {
        command = usart_receive();
        if (command == '1') {
            PORTB |= (1<<PB0);
            usart_print("LED ON\\r\\n");
        } else if (command == '0') {
            PORTB &= ~(1<<PB0);
            usart_print("LED OFF\\r\\n");
        }
    }
}
'''
L11_2=L11_COMMON+L11_RX+L11_MAIN
if __name__=='__main__':
    from labkit import verify_c
    for nm,c,f in [('L1',L1,8000000),('L2a',L2_BLINK,8000000),('L2b',L2_TWO,8000000),('L2c',L2_EIGHT,8000000),('L3a',L3_BLINK,8000000),('L3b',L3_TOGGLE,8000000),
        ('L4a',L4_CC0,8000000),('L4b',L4_CA0,8000000),('L4c',L4_BDAY,8000000),('L4d',L4_BTN,8000000),('L5a',L5_FIX,8000000),('L5b',L5_IF,8000000),('L5c',L5_SW,8000000),('L5d',L5_TAB,8000000),
        ('L6',L6,8000000),('L7a',L7_1,8000000),('L7b',L7_2,8000000),('L8a',L8_1,11059200),('L8b',L8_2,11059200),('L9',L9,8000000),('L10',L10,8000000)]:
        verify_c(c,'klein-'+nm,fcpu=f)
    verify_c(L11_1,'klein-L11a',fcpu=1000000);verify_c(L11_2,'klein-L11b',fcpu=1000000)
