module.exports = {
  name: 'hello',
  run(args) {
    return { ok: true, args, msg: 'Node plugin system online' };
  },
};
