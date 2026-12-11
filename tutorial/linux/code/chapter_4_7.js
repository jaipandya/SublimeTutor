// This file is used in unit 4.7 of the tutorial (Goto Reference).

function greet(name) {
  return 'Hello, ' + name + '!';
}

function welcome() {
  console.log(greet('reader'));
}

function farewell() {
  console.log(greet('friend') + ' See you soon.');
}

welcome();
farewell();
